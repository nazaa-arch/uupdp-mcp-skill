"""Reproducible evaluation runner for uupdp-mcp-skill (PII scanner & catalog mapping)."""

from __future__ import annotations

import json
import math
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from uupdp_mcp import __version__, get_catalog_version, load_catalog, scan_pii

EVAL_DIR = Path(__file__).resolve().parent
DATASET_PATH = EVAL_DIR / "dataset.json"
RESULTS_PATH = EVAL_DIR / "results.json"


def wilson_ci_95(successes: int, total: int) -> tuple[float, float]:
    """Compute 95% Wilson score confidence interval for a binomial proportion."""
    if total == 0:
        return (0.0, 0.0)
    z = 1.959963984540054
    p = successes / total
    denom = 1.0 + (z * z) / total
    center = (p + (z * z) / (2.0 * total)) / denom
    margin = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * total)) / total)) / denom
    return (round(max(0.0, center - margin), 4), round(min(1.0, center + margin), 4))


def run_evaluation() -> dict[str, Any]:
    """Run PII detection and catalog mapping evaluation and return structured results."""
    dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    catalog = load_catalog()

    tp = fp = fn = 0
    exact_case_matches = 0
    pii_failures: list[dict[str, Any]] = []

    for case in dataset["pii_cases"]:
        expected = {(item[0], item[1]) for item in case["expected"]}
        found_raw = scan_pii(case["text"])
        predicted = {(str(f["category"]), str(f["value"])) for f in found_raw}

        case_tp = len(expected & predicted)
        case_fp = len(predicted - expected)
        case_fn = len(expected - predicted)
        tp += case_tp
        fp += case_fp
        fn += case_fn

        if expected == predicted:
            exact_case_matches += 1
        else:
            pii_failures.append(
                {
                    "id": case["id"],
                    "description": case["description"],
                    "false_positives": sorted(list(x) for x in (predicted - expected)),
                    "false_negatives": sorted(list(x) for x in (expected - predicted)),
                }
            )

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    mapping_passed = 0
    mapping_failures: list[dict[str, Any]] = []
    for mcase in dataset["catalog_mapping_cases"]:
        mapped_ids = {c.id for c in catalog.map_system_to_controls(mcase["profile"])}
        missing = sorted(set(mcase["expected_must_include"]) - mapped_ids)
        unexpected = sorted(set(mcase["expected_must_exclude"]) & mapped_ids)
        if not missing and not unexpected:
            mapping_passed += 1
        else:
            mapping_failures.append(
                {
                    "id": mcase["id"],
                    "missing": missing,
                    "unexpected": unexpected,
                }
            )

    total_pii_cases = len(dataset["pii_cases"])
    total_map_cases = len(dataset["catalog_mapping_cases"])

    results: dict[str, Any] = {
        "evaluated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "package_version": __version__,
        "catalog_version": get_catalog_version(),
        "legal_review_status": catalog.manifest.review_status,
        "dataset": {
            "path": "eval/dataset.json",
            "synthetic": True,
            "pii_cases_count": total_pii_cases,
            "catalog_mapping_cases_count": total_map_cases,
        },
        "pii_detection": {
            "true_positives": tp,
            "false_positives": fp,
            "false_negatives": fn,
            "precision": round(precision, 4),
            "precision_ci95": list(wilson_ci_95(tp, tp + fp)),
            "recall": round(recall, 4),
            "recall_ci95": list(wilson_ci_95(tp, tp + fn)),
            "f1": round(f1, 4),
            "exact_case_accuracy": round(exact_case_matches / total_pii_cases, 4),
            "exact_case_ci95": list(wilson_ci_95(exact_case_matches, total_pii_cases)),
            "failures": pii_failures,
        },
        "catalog_mapping": {
            "passed": mapping_passed,
            "total": total_map_cases,
            "accuracy": round(mapping_passed / total_map_cases, 4),
            "accuracy_ci95": list(wilson_ci_95(mapping_passed, total_map_cases)),
            "failures": mapping_failures,
        },
        "limitations": [
            (
                "Dataset evaluasi berisi 14 kasus PII sintetis dan 4 skenario pemetaan kontrol; "
                "ukuran sampel kecil sehingga interval kepercayaan 95% lebar."
            ),
            (
                "Scanner PII berbasis pola regex + validasi struktur NIK belum menggunakan "
                "pemahaman konteks semantik, sehingga angka 16 digit non-NIK yang kebetulan "
                "memenuhi struktur kode provinsi + tanggal lahir tetap terdeteksi sebagai false "
                "positive (lihat kasus pii-14)."
            ),
            (
                "Nomor HP Indonesia yang ditulis dengan pemisah tanda hubung/spasi di tengah teks "
                "bebas (misalnya 0812-3456-7890, kasus pii-10) belum tertangkap oleh scan_pii "
                "meskipun validate_phone_id menerimanya."
            ),
            (
                "Katalog kontrol v1.1.0 telah menjalani tinjauan sejawat berlatar hukum oleh "
                "Alvi Rahmawati, S.H. (Mahasiswi Magister Hukum, 2026-12-24; status: "
                "peer_reviewed_legal_background, bukan pendapat hukum resmi), namun nomor pasal "
                "pelaksana spesifik PP 33/2026 masih berasal dari sumber sekunder "
                "(pending_official_copy terhadap salinan resmi JDIH) dan cakupan baru meliputi "
                "12 kontrol inti."
            ),
        ],
    }
    return results


def main() -> None:
    results = run_evaluation()
    RESULTS_PATH.write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
