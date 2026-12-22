import pandas as pd
import pytest

from src.longitudinal_analysis import build_longitudinal_summary


def sample():
    return pd.DataFrame({
        "CustomerId": ["a", "b", "a", "c"],
        "ReportingPeriod": ["2025-01-01", "2025-01-01", "2025-02-01", "2025-02-01"],
        "Exited": [0, 1, 0, 0],
    })


def test_builds_period_and_repeat_customer_summaries_without_exposing_ids():
    periods, transitions = build_longitudinal_summary(sample())
    assert periods["Customers observed"].tolist() == [2, 2]
    assert periods["Observed churn (%)"].tolist() == [50.0, 0.0]
    assert transitions.loc[0, "Customers observed again"] == 1
    assert transitions.loc[0, "Repeat-customer retention (%)"] == 50.0
    assert "CustomerId" not in periods.columns
    assert "CustomerId" not in transitions.columns


def test_requires_multiple_periods():
    frame = sample().query("ReportingPeriod == '2025-01-01'")
    with pytest.raises(ValueError, match="two distinct reporting periods"):
        build_longitudinal_summary(frame)


def test_rejects_duplicate_customer_period_rows():
    frame = pd.concat([sample(), sample().iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="at most one row"):
        build_longitudinal_summary(frame)


def test_rejects_unparseable_periods():
    frame = sample()
    frame["ReportingPeriod"] = "unknown"
    with pytest.raises(ValueError, match="parseable dates"):
        build_longitudinal_summary(frame)
