"""Unit tests for optional hybrid NER backends."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pytest

from uupdp_mcp.ner import (
    HeuristicNerBackend,
    OnnxNerBackend,
    TransformersNerBackend,
    load_ner_backend,
)
from uupdp_mcp.pii import redact_pii, scan_pii


class TestHeuristicNerBackend:
    def test_detects_honorific_person_and_address(self) -> None:
        backend = HeuristicNerBackend()
        text = (
            "Pemohon Bapak Budi Santoso berdomisili di "
            "Jl. Jend. Sudirman No. 45, RT 02/RW 05, Kel. Karet."
        )
        spans = backend.detect(text)
        by_cat = {s.category: s.value for s in spans}
        assert by_cat["PERSON_ID"] == "Budi Santoso"
        assert "Jl. Jend. Sudirman" in by_cat["ADDRESS_ID"]

    def test_skips_non_person_tokens_after_honorific(self) -> None:
        backend = HeuristicNerBackend()
        assert backend.detect("Nama PT Nusantara Jaya") == []
        assert backend.detect("a.n. Direktur Keuangan") == []

    def test_integration_with_scan_and_redact_pii(self) -> None:
        text = "Ibu Sari Dewi, email sari@contoh.id, RT 03/RW 04"
        assert {f["category"] for f in scan_pii(text)} == {"EMAIL"}
        with_ner = scan_pii(text, enable_ner=True)
        assert {f["category"] for f in with_ner} == {"PERSON_ID", "EMAIL", "ADDRESS_ID"}
        redacted = redact_pii(text, enable_ner=True)
        assert "[REDACTED_PERSON_ID]" in redacted
        assert "[REDACTED_EMAIL]" in redacted
        assert "[REDACTED_ADDRESS_ID]" in redacted


@dataclass
class _FakeEncoded:
    ids: list[int]
    attention_mask: list[int]
    offsets: list[tuple[int, int]]


class _FakeTokenizer:
    def encode(self, _text: str) -> _FakeEncoded:
        return _FakeEncoded(
            ids=[101, 10, 11, 12, 102],
            attention_mask=[1, 1, 1, 1, 1],
            offsets=[(0, 0), (0, 4), (5, 12), (13, 18), (0, 0)],
        )


class _FakeSession:
    def run(self, _output_names: Any, _inputs: dict[str, Any]) -> list[list[list[list[float]]]]:
        # Labels: 0=O, 1=B-PER, 2=I-PER, 5=B-LOC
        logits = [
            [10.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            [0.0, 10.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            [0.0, 0.0, 10.0, 0.0, 0.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, 0.0, 0.0, 10.0, 0.0],
            [10.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        ]
        return [[logits]]


class TestOptionalMlBackends:
    def test_onnx_missing_dependency_raises_clear_error(self) -> None:
        with pytest.raises(ImportError, match=r"uupdp-mcp-skill\[ml\]"):
            OnnxNerBackend("model.onnx", "tokenizer.json")

    def test_transformers_missing_dependency_raises_clear_error(self) -> None:
        with pytest.raises(ImportError, match=r"uupdp-mcp-skill\[transformers\]"):
            TransformersNerBackend()

    def test_onnx_bio_decoding_with_mock_session(self) -> None:
        backend = OnnxNerBackend(session=_FakeSession(), tokenizer=_FakeTokenizer())
        text = "Budi Santoso Depok"
        spans = backend.detect(text)
        assert [(s.category, s.value, s.source) for s in spans] == [
            ("PERSON_ID", "Budi Santoso", "onnx_ner"),
            ("ADDRESS_ID", "Depok", "onnx_ner"),
        ]

    def test_transformers_decoding_with_mock_pipeline(self) -> None:
        def _fake_pipe(_text: str) -> list[dict[str, Any]]:
            return [
                {"entity_group": "PER", "score": 0.96, "start": 0, "end": 12},
                {"entity_group": "ORG", "score": 0.99, "start": 16, "end": 22},
                {"entity_group": "LOC", "score": 0.91, "start": 26, "end": 33},
                {"entity_group": "PER", "score": 0.2, "start": 34, "end": 38},
            ]

        backend = TransformersNerBackend(ner_pipeline=_fake_pipe, min_score=0.5)
        text = "Budi Santoso di PT ABC di Jakarta Xxxx"
        spans = backend.detect(text)
        assert [(s.category, s.value) for s in spans] == [
            ("PERSON_ID", "Budi Santoso"),
            ("ADDRESS_ID", "Jakarta"),
        ]

    def test_load_ner_backend_factory(self) -> None:
        assert isinstance(load_ner_backend("heuristic"), HeuristicNerBackend)
        with pytest.raises(ValueError, match="Unsupported NER backend"):
            load_ner_backend("unknown")
