import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.pipeline import Pipeline
from unicodedata import category

from triage.data import DEFAULT_DATA_PATH, load_tickets, prepare_tickets, split_tickets

DEFAULT_MODEL_PATH = Path("models/model.joblib")
DEFAULT_METRICS_PATH = Path("models/metrics.json")

def build_classifier(max_features: int = 20000, c: float = 2.0) -> Pipeline:
    return Pipeline(
        steps=[
            (
                "tfidf",
                TfidfVectorizer(
                    max_features=max_features,
                    ngram_range=(1, 2),
                    stop_words="english",
                    sublinear_tf=True,
                )
            ),
            (
                "clf",
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced",
                    C=c,
                    random_state=42,
                )
            )
        ]
    )

def _fit_and_evaluate(x_train: pd.Series, y_train: pd.Series, x_test: pd.Series, y_test: pd.Series, max_features: int = 20_000) -> tuple[Pipeline, dict[str, Any]]:
    model = build_classifier(max_features=max_features)
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)

    metrics = {
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "macro_f1": round(float(f1_score(y_test, predictions, average="macro", zero_division=0)), 4),
        "weighted_f1": round(float(f1_score(y_test, predictions, average="weighted", zero_division=0)), 4),
        "report": classification_report(y_test, predictions, output_dict=True, zero_division=0),
    }
    return model, metrics

def _normalized_counts(series: pd.Series) -> dict[str, float]:
    counts = series.value_counts(normalize=True)
    return {str(k):round(float(v), 4) for k, v in counts.items()}

def train_models(data_path: Path = DEFAULT_DATA_PATH, model_path: Path = DEFAULT_MODEL_PATH, metrics_path: Path = DEFAULT_METRICS_PATH, max_features: int = 20_000) -> dict[str, Any]:
    raw_df = load_tickets(data_path)
    df = prepare_tickets(raw_df)
    train_df, test_df = split_tickets(df)

    category_model, category_metrics = _fit_and_evaluate(train_df["text"], train_df["queue"], test_df["text"], test_df["queue"], max_features = max_features)
    urgency_model, urgency_metrics = _fit_and_evaluate(test_df["text"], test_df["priority"], test_df["text"], test_df["priority"], max_features = max_features)

    metadata = {
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "data_path": str(data_path),
        "n_total": int(len(df)),
        "n_train": int(len(train_df)),
        "n_test": int(len(test_df)),
        "categories": [str(c) for c in category_model.classes_],
        "urgencies": [str(u) for u in urgency_model.classes_],
        "category_distribution": _normalized_counts(train_df["queue"]),
        "urgency_distribution": _normalized_counts(train_df["priority"]),
    }

    bundle = {
        "category_model": category_model,
        "urgency_model": urgency_model,
        "metadata": metadata,
    }

    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, model_path, compress=3)

    metrics_payload = {
        "metadata": metadata,
        "category": category_metrics,
        "urgency": urgency_metrics,
    }
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(metrics_payload, indent=2), encoding="utf-8")

    return metrics_payload

def main() -> None:
    parser = argparse.ArgumentParser(description="Train support ticket triage models")
    parser.add_argument("--data-path", type=Path, default=DEFAULT_DATA_PATH)
    parser.add_argument("--model-path", type=Path, default=DEFAULT_MODEL_PATH)
    parser.add_argument("--metrics-path", type=Path, default=DEFAULT_METRICS_PATH)
    parser.add_argument("--max-features", type=int, default=20_000)
    args = parser.parse_args()

    metrics = train_models(args.data_path, args.model_path, args.metrics_path, args.max_features)

    print(
        f"Category -> accuracy={metrics['category']['accuracy']:.4f}, "
        f"macro_f1={metrics['category']['macro_f1']:.4f}"
    )
    print(
        f"Urgency  -> accuracy={metrics['urgency']['accuracy']:.4f}, "
        f"macro_f1={metrics['urgency']['macro_f1']:.4f}"
    )


if __name__ == "__main__":
    main()

