from collections import Counter
from typing import Any

import pandas as pd

DEFAULT_DRIFT_THRESHOLD = 0.25
MIN_SAMPLES_FOR_DRIFT = 20

def compute_summary(records: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(records)
    if total == 0:
        return {
            "total": 0,
            "avg_confidence": 0.0,
            "low_confidence_rate": 0.0
        }

    confidences = [float(r.get("confidence", 0.0)) for r in records]
    low_confidence_count = sum(1 for r in records if bool(r.get("low_confidence", False)))
    return {
        "total": total,
        "avg_confidence": sum(confidences)/total,
        "low_confidence_rate": low_confidence_count/total
    }

def compute_daily_counts(records: list[dict[str, Any]]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame(columns=["predictions"])

    dates = pd.to_datetime([r.get("timestamp_utc") for r in records], errors="coerce", utc=True).date

    valid_dates = [d for d in dates if pd.notna(d)]
    if not valid_dates:
        return pd.DataFrame(columns=["predictions"])

    counts = Counter(valid_dates)
    df = pd.DataFrame(
        [{"date": day, "predictions": count} for day, count in sorted(counts.items())],
    ).set_index("date")

    return df

def compute_category_comparison(records: list[dict[str, Any]], baseline_dist: dict[str, float]) -> pd.DataFrame:
    total = len(records)
    live_counts = Counter(str(r.get("category", "Unknown")) for r in records)
    categories = sorted(set(baseline_dist) | set(live_counts))

    rows = []
    for category in categories:
        baseline_share = float(baseline_dist.get(category, 0.0))
        live_share = float(live_counts.get(category, 0)/total) if total > 0 else 0.0
        rows.append({
            "category": category,
            "Baseline": baseline_share,
            "Live": live_share
        })

    if not rows:
        return pd.DataFrame(columns=["Baseline", "Live"])

    return pd.DataFrame(rows).set_index("category")

def compute_urgency_counts(records: list[dict[str, Any]]) -> pd.DataFrame:
    counts = Counter(str(r.get("urgency", "unknown")).lower() for r in records)
    ordered = ["low", "medium", "high"]
    extra = sorted(k for k in counts if k not in ordered)
    rows = [{"urgency": level, "count": counts.get(level, 0)} for level in [*ordered, *extra]]
    return pd.DataFrame(rows).set_index("urgency")

def compute_drift_status(records: list[dict[str, Any]], baseline_dist: dict[str, float], *, min_samples: int = MIN_SAMPLES_FOR_DRIFT, threshold: float = DEFAULT_DRIFT_THRESHOLD) -> dict[str, Any]:
    sample_count = len(records)
    if sample_count == 0 or not baseline_dist:
        return {
            "status": "Insufficient data",
            "tvd": 0.0,
            "sample_count": sample_count,
            "min_samples": min_samples,
            "enough_samples": False,
        }

    comparison = compute_category_comparison(records, baseline_dist)
    tvd = float(0.5 * (comparison["Live"] - comparison["Baseline"]).abs().sum())
    enough_samples = sample_count >= min_samples

    if not enough_samples:
        status = "Insufficient data"
    elif tvd >= threshold:
        status = "Drift detected"
    else:
        status = "Normal"

    return {
        "status": status,
        "tvd": round(tvd, 4),
        "sample_count": sample_count,
        "min_samples": min_samples,
        "enough_samples": enough_samples,
    }




