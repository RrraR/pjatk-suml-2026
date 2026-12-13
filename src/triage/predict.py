from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

DEFAULT_MODEL_PATH = Path(__file__).resolve().parents[2] / "models" / "model.joblib"

@dataclass(frozen=True)
class TriageResult:
    category: str
    urgency: str
    confidence: float
    urgency_confidence: float = 0.0

@lru_cache(maxsize=4)
def _load_bundle(model_path_str: str) -> dict[str, Any]:
    path = Path(model_path_str)
    if not path.exists():
        raise FileNotFoundError(f"Trained model not found at {path}. Run `python -m triage.train` first.")
    return joblib.load(path)

def predict_ticket(text: str,  model_path: Path | None = None) -> TriageResult:
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Ticket text must not be empty.")

    resolved_path = (model_path or DEFAULT_MODEL_PATH).resolve()
    bundle = _load_bundle(str(resolved_path))

    category_model = bundle["category_model"]
    category_probs = category_model.predict_proba([cleaned])[0]
    category_idx = int(category_probs.argmax())
    category = str(category_model.classes_[category_idx])
    confidence = float(category_probs[category_idx])

    urgency_model = bundle["urgency_model"]
    urgency_probs = urgency_model.predict_proba([cleaned])[0]
    urgency_idx = int(urgency_probs.argmax())
    urgency = str(urgency_model.classes_[urgency_idx])
    urgency_confidence = float(urgency_probs[urgency_idx])

    return TriageResult(category=category, urgency=urgency, confidence=confidence, urgency_confidence=urgency_confidence)
