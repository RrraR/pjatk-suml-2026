"""Smoke tests for the ticket triage package."""

from pathlib import Path

import pytest

from triage.predict import predict_ticket
from triage.replies import draft_reply
from triage.train import train_models

SAMPLE_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "sample.csv"


def test_predict_ticket_returns_result(tmp_path: Path):
    model_path = tmp_path / "model.joblib"
    train_models(
        data_path=SAMPLE_DATA_PATH,
        model_path=model_path,
        metrics_path=tmp_path / "metrics.json",
        max_features=1000,
    )
    result = predict_ticket(
        "I cannot log into my account and my invoice is wrong.",
        model_path=model_path,
    )
    assert result.category
    assert result.urgency
    assert 0.0 <= result.confidence <= 1.0


def test_predict_ticket_rejects_empty_text():
    with pytest.raises(ValueError):
        predict_ticket("   ")


def test_draft_reply_fallback():
    reply = draft_reply("unknown-category")
    assert "Thank you" in reply
