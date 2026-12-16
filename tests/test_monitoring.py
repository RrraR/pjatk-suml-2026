from triage.monitoring import (
    compute_category_comparison,
    compute_daily_counts,
    compute_drift_status,
    compute_summary,
    compute_urgency_counts,
)


def _sample_records(categories: list[str], urgencies: list[str] | None = None) -> list[dict]:
    urg_list = urgencies or ["medium"] * len(categories)
    return [
        {
            "timestamp_utc": "2026-12-15T10:00:00+00:00",
            "category": cat,
            "urgency": urg,
            "confidence": 0.60,
            "low_confidence": False,
        }
        for cat, urg in zip(categories, urg_list, strict=True)
    ]


def test_compute_summary_empty_and_populated():
    assert compute_summary([]) == {"total": 0, "avg_confidence": 0.0, "low_confidence_rate": 0.0}

    records = [
        {"confidence": 0.80, "low_confidence": False},
        {"confidence": 0.20, "low_confidence": True},
    ]
    summary = compute_summary(records)
    assert summary["total"] == 2
    assert abs(summary["avg_confidence"] - 0.50) < 1e-9
    assert abs(summary["low_confidence_rate"] - 0.50) < 1e-9


def test_compute_daily_and_urgency_counts():
    records = [
        {"timestamp_utc": "2026-12-14T09:00:00+00:00", "urgency": "high"},
        {"timestamp_utc": "2026-12-15T11:00:00+00:00", "urgency": "high"},
        {"timestamp_utc": "2026-12-15T12:00:00+00:00", "urgency": "low"},
    ]
    daily = compute_daily_counts(records)
    assert list(daily["predictions"]) == [1, 2]

    urg = compute_urgency_counts(records)
    assert int(urg.loc["high", "count"]) == 2
    assert int(urg.loc["low", "count"]) == 1
    assert int(urg.loc["medium", "count"]) == 0


def test_compute_drift_status_insufficient_samples():
    baseline = {"Billing and Payments": 0.5, "Technical Support": 0.5}
    records = _sample_records(["Billing and Payments"] * 5)
    drift = compute_drift_status(records, baseline, min_samples=20)
    assert drift["status"] == "Insufficient data"
    assert drift["enough_samples"] is False


def test_compute_drift_status_normal_vs_drift():
    baseline = {"Billing and Payments": 0.5, "Technical Support": 0.5}

    balanced = _sample_records(["Billing and Payments"] * 10 + ["Technical Support"] * 10)
    normal = compute_drift_status(balanced, baseline, min_samples=20, threshold=0.25)
    assert normal["status"] == "Normal"
    assert normal["tvd"] == 0.0

    skewed = _sample_records(["Billing and Payments"] * 20)
    drifted = compute_drift_status(skewed, baseline, min_samples=20, threshold=0.25)
    assert drifted["status"] == "Drift detected"
    assert drifted["tvd"] == 0.5

    comp = compute_category_comparison(skewed, baseline)
    assert list(comp.columns) == ["Baseline", "Live"]