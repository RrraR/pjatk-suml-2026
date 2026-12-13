from pathlib import Path

from triage.logging_store import (
    PREVIEW_MAX_CHARS,
    build_record,
    load_predictions,
    log_prediction,
)
from triage.predict import TriageResult


def test_build_record_truncates_and_flags_low_confidence():
    long_text = "word " * 80
    result = TriageResult(
        category="Product Support",
        urgency="medium",
        confidence=0.18,
        urgency_confidence=0.40,
    )
    record = build_record(long_text, result, confidence_threshold=0.30)

    assert record["low_confidence"] is True
    assert record["text_length"] > PREVIEW_MAX_CHARS
    assert record["text_preview"].endswith("...")
    assert len(record["text_preview"]) == PREVIEW_MAX_CHARS + 3


def test_log_and_load_predictions_local_roundtrip(tmp_path: Path):
    log_file = tmp_path / "predictions.jsonl"
    r1 = TriageResult(category="Billing and Payments", urgency="high", confidence=0.85, urgency_confidence=0.72)
    r2 = TriageResult(category="IT Support", urgency="low", confidence=0.55, urgency_confidence=0.61)

    assert log_prediction("First ticket", r1, log_path=log_file) is True
    assert log_prediction("Second ticket", r2, log_path=log_file) is True

    records = load_predictions(log_path=log_file, limit=10)
    assert len(records) == 2
    assert records[0]["text_preview"] == "Second ticket"
    assert records[1]["category"] == "Billing and Payments"


def test_load_predictions_missing_file_returns_empty(tmp_path: Path):
    assert load_predictions(log_path=tmp_path / "missing.jsonl") == []


def test_log_prediction_returns_false_on_error(tmp_path: Path, monkeypatch):
    def _boom(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr("triage.logging_store._write_local", _boom)
    result = TriageResult(category="General Inquiry", urgency="low", confidence=0.5, urgency_confidence=0.5)

    assert log_prediction("Test ticket", result, log_path=tmp_path / "predictions.jsonl") is False