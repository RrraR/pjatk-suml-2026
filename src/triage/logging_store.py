import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from triage.predict import TriageResult

logger = logging.getLogger(__name__)

DEFAULT_LOG_PATH = Path("logs/predictions.jsonl")
DEFAULT_TABLE_NAME = "predictions"
PREVIEW_MAX_CHARS = 160

def build_record(text: str, result: TriageResult, confidence_threshold: float = 0.3) -> dict[str, Any]:
    normalized = " ".join(text.split())
    preview = normalized[:PREVIEW_MAX_CHARS]
    if len(normalized) > PREVIEW_MAX_CHARS:
        preview = f"{preview}..."

    return {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "text_preview": preview,
        "text_length": len(normalized),
        "category": result.category,
        "urgency": result.urgency,
        "confidence": round(float(result.confidence), 4),
        "urgency_confidence": round(float(result.urgency_confidence), 4),
        "low_confidence": bool(result.confidence < confidence_threshold),
    }

def _get_azure_table_client(account_url: str, table_name: str):
    from azure.data.tables import TableServiceClient
    from azure.identity import DefaultAzureCredential

    service = TableServiceClient(endpoint=account_url, credential=DefaultAzureCredential())
    return service.create_table_if_not_exists(table_name=table_name)


def _write_local(record: dict[str, Any], log_path: Path) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")


def _write_azure(record: dict[str, Any], account_url: str, table_name: str) -> None:
    now = datetime.now(UTC)
    entity = {
        "PartitionKey": now.strftime("%Y-%m-%d"),
        "RowKey": f"{now.strftime('%Y%m%dT%H%M%S%f')}_{uuid4().hex[:8]}",
        **record,
    }
    client = _get_azure_table_client(account_url, table_name)
    client.upsert_entity(entity=entity)


def log_prediction(
    text: str,
    result: TriageResult,
    *,
    account_url: str = "",
    log_path: Path = DEFAULT_LOG_PATH,
    table_name: str = DEFAULT_TABLE_NAME,
    confidence_threshold: float = 0.3,
) -> bool:
    record = build_record(text, result, confidence_threshold)
    try:
        if account_url.strip():
            _write_azure(record, account_url.strip(), table_name)
        else:
            _write_local(record, log_path)
        return True
    except Exception:
        logger.exception("Failed to log prediction")
        return False


def _read_local(log_path: Path, limit: int) -> list[dict[str, Any]]:
    if not log_path.exists():
        return []

    records: list[dict[str, Any]] = []
    with log_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                logger.warning("Skipping malformed log line in %s", log_path)
        records.sort(key=lambda r: r.get("timestamp_utc", ""), reverse=True)
        return records[:limit]

def _read_azure(account_url: str, table_name: str, limit: int) -> list[dict[str, Any]]:
    client = _get_azure_table_client(account_url, table_name)
    records: list[dict[str, Any]] = []
    for entity in client.list_entities():
        records.append({
            "timestamp_utc": entity.get("timestamp_utc", ""),
            "text_preview": entity.get("text_preview", ""),
            "text_length": entity.get("text_length", 0),
            "category": entity.get("category", ""),
            "urgency": entity.get("urgency", ""),
            "confidence": entity.get("confidence", 0.0),
            "urgency_confidence": entity.get("urgency_confidence", 0.0),
            "low_confidence": entity.get("low_confidence", False),
        })

    records.sort(key=lambda r: r.get("timestamp_utc", ""), reverse=True)
    return records[:limit]

def load_predictions(*, account_url: str = "", log_path: Path = DEFAULT_LOG_PATH, table_name: str = DEFAULT_TABLE_NAME, limit: int = 200) -> list[dict[str, Any]]:
    try:
        if account_url.strip():
            return _read_azure(account_url.strip(), table_name, limit)
        else:
            return _read_local(log_path, limit)
    except Exception:
        logger.exception("Failed to load prediction logs")
        return []
