"""Optional pluggable NER backends for hybrid Indonesian PII detection.

Core ``uupdp-mcp-skill`` stays strictly zero-ML (``PyYAML`` only). Users who want
person-name and street-address detection can either use the zero-dependency
:class:`HeuristicNerBackend` or install optional extras:

- ``pip install "uupdp-mcp-skill[ml]"`` for :class:`OnnxNerBackend`
- ``pip install "uupdp-mcp-skill[transformers]"`` for :class:`TransformersNerBackend`
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable


@dataclass(frozen=True)
class NerSpan:
    """Entity span produced by a NER backend."""

    category: str
    value: str
    start: int
    end: int
    confidence: float
    source: str


@runtime_checkable
class NerBackend(Protocol):
    """Protocol implemented by all optional NER backends."""

    def detect(self, text: str) -> list[NerSpan]:
        """Detect PII-relevant named entity spans in ``text``."""
        ...


_HONORIFIC_PERSON_RE: re.Pattern[str] = re.compile(
    r"(?<!\w)(?:Bapak|Pak|Ibu|Bu|Sdr\.?|Saudara|Saudari|Tn\.?|Ny\.?|"
    r"dr\.?|Dr\.?|Ir\.?|Prof\.?|H\.?|Hj\.?|a\.n\.?|atas\s+nama|"
    r"nama\s+lengkap\s*[:\-]?|nama\s*[:\-])\s+"
    r"([A-Z][a-zA-Z'.]{1,24}(?:\s+(?:bin|binti|van|de|al|[A-Z][a-zA-Z'.]{1,24})){0,3})",
)

_NON_PERSON_FIRST_TOKENS: frozenset[str] = frozenset(
    {
        "PT",
        "CV",
        "UD",
        "TBK",
        "NIK",
        "KTP",
        "KK",
        "NPWP",
        "BPJS",
        "DIPA",
        "RUP",
        "SPK",
        "SK",
        "NIP",
        "NIB",
        "NPSN",
        "KBLI",
        "NO",
        "NOMOR",
        "JL",
        "JALAN",
        "KOTA",
        "KAB",
        "KABUPATEN",
        "PROV",
        "PROVINSI",
        "KEC",
        "KECAMATAN",
        "KEL",
        "KELURAHAN",
        "DESA",
        "RT",
        "RW",
        "EMAIL",
        "HP",
        "TELP",
        "TELEPON",
        "TANGGAL",
        "ALAMAT",
        "PERUSAHAAN",
        "BANK",
        "JAKARTA",
        "BANDUNG",
        "SURABAYA",
        "MEDAN",
        "MAKASSAR",
        "SEMARANG",
        "YOGYAKARTA",
        "DENPASAR",
        "PALEMBANG",
        "BALIKPAPAN",
        "DIREKTUR",
        "MANAJER",
        "MENTERI",
        "BUPATI",
        "GUBERNUR",
        "WALIKOTA",
        "PRESIDEN",
        "DOKTER",
        "LENGKAP",
        "YANG",
        "TERHORMAT",
    }
)

_STREET_ADDRESS_RE: re.Pattern[str] = re.compile(
    r"(?<!\w)(?:Jl\.?|Jalan)\s+[A-Z0-9][A-Za-z0-9.\-/ ]{2,55}"
    r"(?:,\s*(?:Blok|Gang|Gg\.?)\s*[A-Za-z0-9\-/ ]{1,16})?"
    r"(?:,\s*RT\.?\s*\d{1,3}\s*/?\s*RW\.?\s*\d{1,3})?"
    r"(?:,\s*(?:Kel\.?|Kelurahan|Desa|Kec\.?|Kecamatan)\s+[A-Za-z][A-Za-z .]{1,28})*",
    re.IGNORECASE,
)

_RT_RW_BLOCK_RE: re.Pattern[str] = re.compile(
    r"\bRT\.?\s*\d{1,3}\s*(?:/|,|\s+)\s*RW\.?\s*\d{1,3}"
    r"(?:,\s*(?:Kel\.?|Kelurahan|Desa|Kec\.?|Kecamatan)\s+[A-Za-z][A-Za-z .]{1,28})?",
    re.IGNORECASE,
)

_LABEL_TO_CATEGORY: dict[str, str] = {
    "PER": "PERSON_ID",
    "PERSON": "PERSON_ID",
    "PERSON_ID": "PERSON_ID",
    "LOC": "ADDRESS_ID",
    "LOCATION": "ADDRESS_ID",
    "ADDR": "ADDRESS_ID",
    "ADDRESS": "ADDRESS_ID",
    "ADDRESS_ID": "ADDRESS_ID",
}


class HeuristicNerBackend:
    """Zero-dependency Indonesian heuristic NER backend for names and addresses."""

    def detect(self, text: str) -> list[NerSpan]:
        """Detect honorific-anchored person names and Indonesian street/RT-RW addresses."""
        spans: list[NerSpan] = []

        for match in _HONORIFIC_PERSON_RE.finditer(text):
            raw_name = match.group(1).strip()
            tokens = raw_name.split()
            kept: list[str] = []
            for tok in tokens:
                clean_tok = tok.strip(".,").upper()
                if clean_tok in _NON_PERSON_FIRST_TOKENS:
                    break
                kept.append(tok)
            if not kept:
                continue
            name = " ".join(kept).rstrip(".,")
            if len(name) < 2:
                continue
            start = match.start(1)
            end = start + len(name)
            conf = 0.84 if len(kept) >= 2 else 0.72
            spans.append(NerSpan("PERSON_ID", text[start:end], start, end, conf, "heuristic_ner"))

        for match in _STREET_ADDRESS_RE.finditer(text):
            val = match.group(0).strip(" ,.;")
            if len(val) < 8:
                continue
            start = match.start(0)
            end = start + len(val)
            # Boost confidence if street number or RT/RW marker is present.
            conf = (
                0.86 if re.search(r"\b(?:no\.?|nomor|rt\.?|rw\.?)\b", val, re.IGNORECASE) else 0.74
            )
            spans.append(NerSpan("ADDRESS_ID", text[start:end], start, end, conf, "heuristic_ner"))

        for match in _RT_RW_BLOCK_RE.finditer(text):
            val = match.group(0).strip(" ,.;")
            start = match.start(0)
            end = start + len(val)
            if any(start < s.end and end > s.start for s in spans if s.category == "ADDRESS_ID"):
                continue
            spans.append(NerSpan("ADDRESS_ID", text[start:end], start, end, 0.82, "heuristic_ner"))

        spans.sort(key=lambda s: (s.start, s.end))
        return spans


class OnnxNerBackend:
    """Optional ONNX Runtime token-classification NER backend (requires ``[ml]`` extra)."""

    def __init__(
        self,
        model_path: str | None = None,
        tokenizer_path: str | None = None,
        *,
        id2label: dict[int, str] | None = None,
        session: Any | None = None,
        tokenizer: Any | None = None,
        min_score: float = 0.5,
    ) -> None:
        self._min_score = min_score
        self._id2label = id2label or {
            0: "O",
            1: "B-PER",
            2: "I-PER",
            3: "B-ORG",
            4: "I-ORG",
            5: "B-LOC",
            6: "I-LOC",
        }

        if session is not None and tokenizer is not None:
            self._session = session
            self._tokenizer = tokenizer
            return

        try:
            import onnxruntime as ort  # type: ignore[import-not-found]
            from tokenizers import Tokenizer  # type: ignore[import-not-found]
        except ImportError as exc:
            raise ImportError(
                "OnnxNerBackend requires optional extra [ml]. "
                'Install with: pip install "uupdp-mcp-skill[ml]"'
            ) from exc

        if not model_path or not tokenizer_path:
            raise ValueError("model_path and tokenizer_path are required when session is None.")
        self._session = ort.InferenceSession(model_path)
        self._tokenizer = Tokenizer.from_file(tokenizer_path)

    def detect(self, text: str) -> list[NerSpan]:
        """Run BIO token classification and return mapped PII spans."""
        encoded = self._tokenizer.encode(text)
        input_ids = [encoded.ids]
        attention_mask = [encoded.attention_mask]
        offsets: list[tuple[int, int]] = list(encoded.offsets)

        inputs: dict[str, Any] = {"input_ids": input_ids, "attention_mask": attention_mask}
        outputs = self._session.run(None, inputs)
        logits = outputs[0][0]

        spans: list[NerSpan] = []
        active_cat: str | None = None
        active_start = 0
        active_end = 0
        active_scores: list[float] = []

        def _flush() -> None:
            nonlocal active_cat, active_scores
            if active_cat is not None and active_end > active_start:
                avg_score = sum(active_scores) / max(1, len(active_scores))
                if avg_score >= self._min_score:
                    spans.append(
                        NerSpan(
                            active_cat,
                            text[active_start:active_end],
                            active_start,
                            active_end,
                            round(avg_score, 4),
                            "onnx_ner",
                        )
                    )
            active_cat = None
            active_scores = []

        for idx, token_logits in enumerate(logits):
            if idx >= len(offsets):
                break
            start, end = offsets[idx]
            if start == end:
                continue
            label_id = max(range(len(token_logits)), key=lambda i: float(token_logits[i]))
            score = _softmax_max(token_logits)
            label = self._id2label.get(label_id, "O")
            if label == "O" or "-" not in label:
                _flush()
                continue
            prefix, raw_type = label.split("-", 1)
            mapped = _LABEL_TO_CATEGORY.get(raw_type.upper())
            if mapped is None:
                _flush()
                continue
            if prefix == "B" or active_cat != mapped:
                _flush()
                active_cat = mapped
                active_start = start
                active_end = end
                active_scores = [score]
            else:
                active_end = end
                active_scores.append(score)

        _flush()
        return spans


class TransformersNerBackend:
    """Optional HuggingFace Transformers NER backend (requires ``[transformers]`` extra)."""

    def __init__(
        self,
        model_name: str = "cahya/bert-base-indonesian-NER",
        *,
        ner_pipeline: Any | None = None,
        min_score: float = 0.5,
    ) -> None:
        self._min_score = min_score
        if ner_pipeline is not None:
            self._pipeline = ner_pipeline
            return

        try:
            from transformers import pipeline  # type: ignore[import-not-found]
        except ImportError as exc:
            raise ImportError(
                "TransformersNerBackend requires optional extra [transformers]. "
                'Install with: pip install "uupdp-mcp-skill[transformers]"'
            ) from exc

        self._pipeline = pipeline(
            "token-classification",
            model=model_name,
            aggregation_strategy="simple",
        )

    def detect(self, text: str) -> list[NerSpan]:
        """Run the HuggingFace NER pipeline and map entities to PII categories."""
        raw_entities = self._pipeline(text)
        spans: list[NerSpan] = []
        for ent in raw_entities:
            entity_group = str(ent.get("entity_group") or ent.get("entity") or "")
            entity_key = entity_group.split("-", 1)[-1].upper()
            mapped = _LABEL_TO_CATEGORY.get(entity_key)
            if mapped is None:
                continue
            score = float(ent.get("score", 0.0))
            if score < self._min_score:
                continue
            start = int(ent["start"])
            end = int(ent["end"])
            if end <= start:
                continue
            spans.append(
                NerSpan(
                    mapped,
                    text[start:end],
                    start,
                    end,
                    round(score, 4),
                    "transformers_ner",
                )
            )
        spans.sort(key=lambda s: (s.start, s.end))
        return spans


def _softmax_max(values: Any) -> float:
    """Compute numerically stable max softmax probability from a 1-D score vector."""
    import math

    seq = [float(v) for v in values]
    if not seq:
        return 0.0
    m = max(seq)
    exps = [math.exp(v - m) for v in seq]
    total = sum(exps)
    if total <= 0.0:
        return 0.0
    return max(exps) / total


def load_ner_backend(kind: str = "heuristic", **kwargs: Any) -> NerBackend:
    """Instantiate a NER backend by name (``heuristic``, ``onnx``, or ``transformers``)."""
    normalized = kind.strip().lower()
    if normalized == "heuristic":
        return HeuristicNerBackend()
    if normalized == "onnx":
        return OnnxNerBackend(**kwargs)
    if normalized == "transformers":
        return TransformersNerBackend(**kwargs)
    raise ValueError(
        f"Unsupported NER backend: {kind!r}. Expected 'heuristic', 'onnx', or 'transformers'."
    )


__all__ = [
    "HeuristicNerBackend",
    "NerBackend",
    "NerSpan",
    "OnnxNerBackend",
    "TransformersNerBackend",
    "load_ner_backend",
]
