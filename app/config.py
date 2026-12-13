"""Application configuration loaded from environment variables."""

import os
from pathlib import Path

APP_TITLE = "Support Ticket Triage Assistant"
AZURE_STORAGE_ACCOUNT_URL = os.getenv("AZURE_STORAGE_ACCOUNT_URL", "")
LOW_CONFIDENCE_THRESHOLD = float(os.getenv("LOW_CONFIDENCE_THRESHOLD", "0.30"))
MAX_TICKET_CHARS = 4000
METRICS_PATH = Path(__file__).resolve().parents[1] / "models" / "metrics.json"
