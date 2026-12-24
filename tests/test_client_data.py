import pandas as pd
import pytest

from src.client_data import prepare_client_source


def client_rows():
    return pd.DataFrame({
        "Year": [2026, 2026],
        "ReportingPeriod": ["2026-02-01", "2026-02-28"],
        "CustomerId": [101, 102],
        "Surname": ["A", "B"],
        "CreditScore": [650, 700],
        "Geography": ["Jaipur", "Delhi"],
        "Gender": ["Female", "Male"],
        "Age": [32, 41],
        "Tenure": [4, 8],
        "Balance": [10000, 25000],
        "NumOfProducts": [1, 2],
        "HasCrCard": [1, 0],
        "IsActiveMember": [1, 0],
        "EstimatedSalary": [50000, 70000],
        "Exited": [0, 1],
    })


def test_client_upload_detects_month_and_excludes_identifiers_from_analytics():
    analytical, label = prepare_client_source(client_rows())
    assert label == "February 2026"
    assert len(analytical) == 2
    assert "CustomerId" not in analytical.columns
    assert "Surname" not in analytical.columns
    assert len(analytical.columns) == 12


def test_client_upload_supports_year_only_reporting_period():
    source = client_rows().drop(columns=["ReportingPeriod", "CustomerId", "Surname"])
    analytical, label = prepare_client_source(source)
    assert label == "2026"
    assert set(analytical["Year"]) == {2026}


def test_client_upload_rejects_missing_analytical_fields():
    source = client_rows().drop(columns=["Exited"])
    with pytest.raises(ValueError, match="Required analytical columns"):
        prepare_client_source(source)


def test_client_upload_derives_year_from_reporting_date():
    source = client_rows().drop(columns=["Year"])
    analytical, label = prepare_client_source(source)
    assert set(analytical["Year"]) == {2026}
    assert label == "February 2026"


def test_client_upload_combines_numeric_month_and_year():
    source = client_rows().drop(columns=["ReportingPeriod", "CustomerId", "Surname"])
    source["Month"] = [2, 2]
    analytical, label = prepare_client_source(source)
    assert label == "February 2026"
    assert set(analytical["Year"]) == {2026}


def test_client_upload_combines_named_month_with_year():
    source = client_rows().drop(columns=["ReportingPeriod", "CustomerId", "Surname"])
    source["Year"] = [2025, 2025]
    source["Month"] = ["February", "February"]
    _, label = prepare_client_source(source)
    assert label == "February 2025"


def test_portfolio_snapshot_rejects_repeated_customer_ids():
    source = client_rows()
    source.loc[1, "CustomerId"] = source.loc[0, "CustomerId"]
    with pytest.raises(ValueError, match="Repeated customer IDs"):
        prepare_client_source(source)
