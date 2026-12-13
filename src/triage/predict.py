"""Placeholder prediction interface for the ticket triage model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TriageResult:
    category: str
    urgency: str
    confidence: float


def predict_ticket(text: str) -> TriageResult:
    """Return a placeholder prediction until the trained model is wired in."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Ticket text must not be empty.")
    return TriageResult(category="technical", urgency="medium", confidence=0.50)
