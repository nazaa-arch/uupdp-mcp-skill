"""Reproducible evaluation runner for uupdp-mcp-skill (PII scanner & catalog mapping)."""

from __future__ import annotations

import json
import math
from collections import defaultdict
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


def _evaluate_pii_mode(
    pii_cases: list[dict[str, Any]],
    *,
    min_confidence: float,
) -> dict[str, Any]:
    tp = fp = fn = 0
    exact_case_matches = 0
    pii_failures: list[dict[str, Any]] = []
    cat_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0})

    for case in pii_cases:
        expected = {(item[0], item[1]) for item in case["expected"]}
        found_raw = scan_pii(case["text"], min_confidence=min_confidence)
        predicted = {(str(f["category"]), str(f["value"])) for f in found_raw}

        matched = expected & predicted
        fps = predicted - expected
        fns = expected - predicted

        tp += len(matched)
        fp += len(fps)
        fn += len(fns)

        for cat, _ in matched:
            cat_stats[cat]["tp"] += 1
        for cat, _ in fps:
            cat_stats[cat]["fp"] += 1
        for cat, _ in fns:
            cat_stats[cat]["fn"] += 1

        if expected == predicted:
            exact_case_matches += 1
        else:
            pii_failures.append(
                {
                    "id": case["id"],
                    "description": case["description"],
                    "false_positives": sorted(list(x) for x in fps),
                    "false_negatives": sorted(list(x) for x in fns),
                }
            )

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    per_category: dict[str, dict[str, Any]] = {}
    for cat in sorted(cat_stats):
        st = cat_stats[cat]
        cp = st["tp"] / (st["tp"] + st["fp"]) if (st["tp"] + st["fp"]) else 0.0
        cr = st["tp"] / (st["tp"] + st["fn"]) if (st["tp"] + st["fn"]) else 0.0
        cf1 = (2 * cp * cr / (cp + cr)) if (cp + cr) else 0.0
        per_category[cat] = {
            "true_positives": st["tp"],
            "false_positives": st["fp"],
            "false_negatives": st["fn"],
            "support": st["tp"] + st["fn"],
            "precision": round(cp, 4),
            "recall": round(cr, 4),
            "f1": round(cf1, 4),
        }

    total_pii_cases = len(pii_cases)
    return {
        "min_confidence": min_confidence,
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
        "per_category": per_category,
        "failures": pii_failures,
    }


def run_evaluation() -> dict[str, Any]:
    """Run PII detection (default & high-precision) and catalog mapping evaluation."""
    dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    catalog = load_catalog()
    pii_cases: list[dict[str, Any]] = list(dataset["pii_cases"])

    default_metrics = _evaluate_pii_mode(pii_cases, min_confidence=0.0)
    high_precision_metrics = _evaluate_pii_mode(pii_cases, min_confidence=0.75)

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

    total_pii_cases = len(pii_cases)
    total_map_cases = len(dataset["catalog_mapping_cases"])

    results: dict[str, Any] = {
        "evaluated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "package_version": __version__,
        "catalog_version": get_catalog_version(),
        "catalog_controls_count": len(catalog.controls),
        "legal_review_status": catalog.manifest.review_status,
        "dataset": {
            "path": "eval/dataset.json",
            "synthetic": True,
            "pii_cases_count": total_pii_cases,
            "catalog_mapping_cases_count": total_map_cases,
        },
        "pii_detection": default_metrics,
        "pii_detection_high_precision": high_precision_metrics,
        "catalog_mapping": {
            "passed": mapping_passed,
            "total": total_map_cases,
            "accuracy": round(mapping_passed / total_map_cases, 4),
            "accuracy_ci95": list(wilson_ci_95(mapping_passed, total_map_cases)),
            "failures": mapping_failures,
        },
        "limitations": [
            (
                f"Dataset evaluasi sintetis diperluas menjadi {total_pii_cases} kasus PII dan "
                f"{total_map_cases} skenario pemetaan kontrol (total "
                f"{total_pii_cases + total_map_cases} kasus), namun tetap sintetis dan belum "
                "mencakup dokumen dunia nyata berformat PDF/OCR atau bahasa daerah."
            ),
            (
                "Mode default (context_aware=True, min_confidence=0.0) menekan false positive "
                "umum dan dokumen publik/admin (DIPA, RUP, Satker, Surat, SK, Putusan, NIB, NIP, "
                "NPSN, KBLI, SPK, Kontrak, Akta), namun dump CSV mentah 16 digit tanpa label sama "
                "sekali tetap terdeteksi (skor 0.62) kecuali mode presisi tinggi "
                "(min_confidence=0.75) atau require_nik_context=True digunakan."
            ),
            (
                "Deteksi nama lengkap (PERSON_ID) dan alamat jalan/RT-RW (ADDRESS_ID) bersifat "
                "opsional melalui enable_ner=True (HeuristicNerBackend nol-dependensi atau "
                "ekstra opsional [ml]/[transformers])."
            ),
            (
                "12 kontrol inti katalog 1.1.0 telah menjalani tinjauan sejawat berlatar hukum "
                "oleh Alvi Rahmawati, S.H. (Mahasiswi Magister Hukum, 2026-12-24; bukan pendapat "
                "hukum resmi). Seluruh 21 kontrol pada katalog 1.3.1 berstatus "
                "verified_official_copy terhadap Salinan Resmi Kemensetneg RI 172 halaman "
                "PP No. 33 Tahun 2026 (LNRI Tahun 2026 Nomor 88, TLNRI Nomor 7190; 12 Bab, "
                "225 Pasal)."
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
