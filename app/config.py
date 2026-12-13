"""Application configuration loaded from environment variables."""

import os

APP_TITLE = "Support Ticket Triage Assistant"
AZURE_STORAGE_ACCOUNT_URL = os.getenv("AZURE_STORAGE_ACCOUNT_URL", "")
