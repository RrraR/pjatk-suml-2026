from pathlib import Path

import pytest

from triage.data import load_tickets, prepare_tickets, split_tickets
from triage.predict import predict_ticket
from triage.train import train_models

SAMPLE_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "sample.csv"


def test_prepare_and_split_tickets():
    raw = load_tickets(SAMPLE_DATA_PATH)
    prepared = prepare_tickets(raw)

    assert list(prepared.columns) == ["text", "queue", "priority"]
    assert len(prepared) == len(raw)
    assert prepared["text"].str.len().gt(0).all()

    train_df, test_df = split_tickets(prepared)
    assert len(train_df) + len(test_df) == len(prepared)
    assert train_df["queue"].nunique() == 10

def test_train_and_predict_roundtrip(tmp_path: Path):
    model_path = tmp_path / "model.joblib"
    metrics_path = tmp_path / "metrics.json"

    metrics = train_models(
        data_path=SAMPLE_DATA_PATH,
        model_path=model_path,
        metrics_path=metrics_path,
        max_features=2000,
    )

    assert model_path.exists()
    assert metrics_path.exists()
    assert 0.0 <= metrics["category"]["accuracy"] <= 1.0
    assert 0.0 <= metrics["urgency"]["accuracy"] <= 1.0

    result = predict_ticket(
        "My invoice shows an incorrect charge for this month.",
        model_path=model_path,
    )
    assert result.category in metrics["metadata"]["categories"]
    assert result.urgency in {"low", "medium", "high"}
    assert 0.0 <= result.confidence <= 1.0

def test_predict_rejects_empty_text(tmp_path: Path):
    with pytest.raises(ValueError):
        predict_ticket("   ", model_path=tmp_path / "unused.joblib")