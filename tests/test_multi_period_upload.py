import pandas as pd
import pytest

from src.multi_period_upload import analyse_uploaded_periods


def sample():
    return pd.DataFrame({
        "ClientKey": ["A", "B", "A", "C", "A", "C"],
        "SnapshotDate": ["2024-12-31", "2024-12-31", "2025-06-30", "2025-06-30", "2026-06-30", "2026-06-30"],
        "ExitFlag": [0, 1, 0, 0, 0, 1],
    })


def test_upload_analysis_builds_period_and_transition_outputs_without_customer_ids():
    periods, transitions, summary = analyse_uploaded_periods(
        sample(), "ClientKey", "SnapshotDate", "ExitFlag"
    )
    assert periods["Year"].tolist() == [2024, 2025, 2026]
    assert periods["Observed churn (%)"].tolist() == [50.0, 0.0, 50.0]
    assert transitions["Customers observed again"].tolist() == [1, 2]
    assert transitions["Repeat-customer retention (%)"].tolist() == [50.0, 100.0]
    assert summary["unique_customers"] == 3
    assert "ClientKey" not in periods.columns
    assert "ClientKey" not in transitions.columns


def test_without_exit_column_does_not_invent_churn():
    periods, transitions, summary = analyse_uploaded_periods(
        sample().drop(columns="ExitFlag"), "ClientKey", "SnapshotDate"
    )
    assert "Observed churn (%)" not in periods.columns
    assert summary["explicit_exit_status_available"] is False
    assert "Repeat-customer retention (%)" in transitions.columns


def test_rejects_duplicate_customer_period_rows():
    frame = pd.concat([sample(), sample().iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="Duplicate customer records"):
        analyse_uploaded_periods(frame, "ClientKey", "SnapshotDate", "ExitFlag")


def test_rejects_non_binary_exit_status():
    frame = sample()
    frame.loc[0, "ExitFlag"] = 2
    with pytest.raises(ValueError, match="numeric 0/1"):
        analyse_uploaded_periods(frame, "ClientKey", "SnapshotDate", "ExitFlag")


def test_rejects_single_period():
    frame = sample().query("SnapshotDate == '2024-12-31'")
    with pytest.raises(ValueError, match="At least two distinct"):
        analyse_uploaded_periods(frame, "ClientKey", "SnapshotDate", "ExitFlag")


def test_rejects_unparseable_dates():
    frame = sample()
    frame.loc[0, "SnapshotDate"] = "unknown"
    with pytest.raises(ValueError, match="could not be read"):
        analyse_uploaded_periods(frame, "ClientKey", "SnapshotDate", "ExitFlag")



def test_accepts_plain_numeric_year_column():
    frame = pd.DataFrame({
        "CustomerKey": ["A", "B", "A", "B"],
        "Year": [2024, 2024, 2025, 2025],
        "Exited": [0, 1, 0, 0],
    })
    periods, transitions, summary = analyse_uploaded_periods(
        frame, "CustomerKey", "Year", "Exited"
    )
    assert summary["years"] == [2024, 2025]
    assert periods["Reporting period"].tolist() == ["2024-12-31", "2025-12-31"]



def test_annual_churn_is_weighted_by_customer_period_counts():
    from src.multi_period_upload import build_annual_period_summary

    periods = pd.DataFrame({
        "Year": [2025, 2025],
        "Customers observed": [10, 90],
        "Observed exits": [5, 9],
    })
    annual = build_annual_period_summary(periods)
    assert annual.loc[0, "Customer-period observations"] == 100
    assert annual.loc[0, "Observed exits"] == 14
    assert annual.loc[0, "Weighted period churn (%)"] == 14.0
    assert annual.loc[0, "Weighted period retention (%)"] == 86.0


def test_rejects_conflicting_column_mappings():
    with pytest.raises(ValueError, match="must map to different columns"):
        analyse_uploaded_periods(sample(), "ClientKey", "SnapshotDate", "ClientKey")


def test_rejects_invalid_year_window():
    with pytest.raises(ValueError, match="start_year"):
        analyse_uploaded_periods(sample(), "ClientKey", "SnapshotDate", start_year=2026, end_year=2024)


def test_annual_summary_rejects_impossible_exit_counts():
    from src.multi_period_upload import build_annual_period_summary

    periods = pd.DataFrame({
        "Year": [2025],
        "Customers observed": [4],
        "Observed exits": [5],
    })
    with pytest.raises(ValueError, match="between zero and customers observed"):
        build_annual_period_summary(periods)

def test_accepts_mixed_date_formats_across_multiple_years():
    frame = pd.DataFrame({
        "CustomerKey": ["A", "B", "A", "B", "A", "B"],
        "SnapshotDate": ["2024-12-31", "2024-12-31", "06/30/2025", "06/30/2025", "2026-06-30", "2026-06-30"],
        "Exited": [0, 1, 0, 0, 0, 1],
    })
    periods, transitions, summary = analyse_uploaded_periods(
        frame, "CustomerKey", "SnapshotDate", "Exited"
    )
    assert summary["years"] == [2024, 2025, 2026]
    assert periods["Year"].tolist() == [2024, 2025, 2026]
    assert len(transitions) == 2


def test_excludes_rows_outside_selected_year_window():
    frame = sample()
    periods, transitions, summary = analyse_uploaded_periods(
        frame, "ClientKey", "SnapshotDate", "ExitFlag",
        start_year=2025, end_year=2026,
    )
    assert summary["years"] == [2025, 2026]
    assert summary["excluded_out_of_range_rows"] == 2
    assert periods["Year"].tolist() == [2025, 2026]
    assert len(transitions) == 1

