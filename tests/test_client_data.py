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


@pytest.mark.parametrize("month_values", [[2, 2], ["February", "February"]])
def test_client_upload_rejects_month_without_year(month_values):
    source = client_rows().drop(columns=["Year", "ReportingPeriod", "CustomerId", "Surname"])
    source["Month"] = month_values
    with pytest.raises(ValueError, match="A Year column is required when the reporting period is supplied as Month"):
        prepare_client_source(source)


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

def test_client_upload_combines_abbreviated_month_with_year():
    source = client_rows().drop(columns=["ReportingPeriod", "CustomerId", "Surname"])
    source["Month"] = ["Feb", "Feb"]
    _, label = prepare_client_source(source)
    assert label == "February 2026"


@pytest.mark.parametrize("invalid_month", [0, 13, 1.5, -1])
def test_client_upload_rejects_invalid_numeric_month(invalid_month):
    source = client_rows().drop(columns=["ReportingPeriod", "CustomerId", "Surname"])
    source["Month"] = [invalid_month, invalid_month]
    with pytest.raises(ValueError, match="Month must contain whole-number values from 1 to 12"):
        prepare_client_source(source)


def test_client_upload_rejects_unrecognized_month_name():
    source = client_rows().drop(columns=["ReportingPeriod", "CustomerId", "Surname"])
    source["Month"] = ["Smarch", "Smarch"]
    with pytest.raises(ValueError, match="Month must contain month numbers"):
        prepare_client_source(source)


def test_portfolio_snapshot_rejects_repeated_customer_ids():
    source = client_rows()
    source.loc[1, "CustomerId"] = source.loc[0, "CustomerId"]
    with pytest.raises(ValueError, match="Repeated customer IDs"):
        prepare_client_source(source)



def test_client_upload_runs_through_shared_portfolio_feature_pipeline():
    from src.data_pipeline import prepare

    source = pd.DataFrame({
        "Year": [2026] * 8,
        "ReportingPeriod": ["2026-02-01"] * 8,
        "CustomerId": [f"C{i:03d}" for i in range(8)],
        "CreditScore": [600 + 10 * i for i in range(8)],
        "Geography": ["Jaipur", "Delhi", "Mumbai", "Pune"] * 2,
        "Gender": ["Female", "Male"] * 4,
        "Age": [22, 31, 42, 53, 64, 35, 46, 57],
        "Tenure": list(range(8)),
        "Balance": [1000.0 * (i + 1) for i in range(8)],
        "NumOfProducts": [1, 2, 3, 2, 1, 2, 3, 1],
        "HasCrCard": [0, 1] * 4,
        "IsActiveMember": [1, 0] * 4,
        "EstimatedSalary": [20000.0 + 5000 * i for i in range(8)],
        "Exited": [0, 1] * 4,
    })

    analytical, label = prepare_client_source(source)
    prepared, balance_threshold = prepare(analytical)

    assert label == "February 2026"
    assert len(prepared) == 8
    assert prepared["Year"].eq(2026).all()
    assert prepared["FinancialValueScore"].between(0, 1).all()
    assert prepared["RSI"].notna().all()
    assert prepared["EngagementScore"].notna().all()
    assert balance_threshold == pytest.approx(analytical["Balance"].quantile(0.75))


def test_client_upload_rejects_fractional_reporting_year():
    source = client_rows()
    source.loc[0, "Year"] = 2025.5
    with pytest.raises(ValueError, match="whole-number reporting years"):
        prepare_client_source(source)



def test_client_upload_rejects_year_mismatch_with_reporting_date():
    source = client_rows()
    source.loc[0, "Year"] = 2025
    with pytest.raises(ValueError, match="do not match the calendar year"):
        prepare_client_source(source)


@pytest.mark.parametrize("column", ["Geography", "Gender"])
def test_client_upload_rejects_blank_required_category_values(column):
    source = client_rows()
    source.loc[0, column] = "   "
    with pytest.raises(ValueError, match=f"{column} contains blank category values"):
        prepare_client_source(source)


def test_client_upload_trims_category_whitespace():
    source = client_rows()
    source["Geography"] = [" Jaipur ", "Delhi "]
    source["Gender"] = [" Female ", "Male "]
    analytical, _ = prepare_client_source(source)
    assert analytical["Geography"].tolist() == ["Jaipur", "Delhi"]
    assert analytical["Gender"].tolist() == ["Female", "Male"]



def test_client_id_alias_is_canonicalized_for_customer_360():
    from src.client_data import canonicalize_client_identifiers

    source = client_rows().rename(columns={"CustomerId": "Customer ID"})
    normalized = canonicalize_client_identifiers(source)
    assert normalized["CustomerId"].tolist() == [101, 102]
    assert normalized["Customer ID"].tolist() == [101, 102]


def test_client_id_alias_conflict_is_rejected():
    from src.client_data import canonicalize_client_identifiers

    source = client_rows()
    source["Customer ID"] = [201, 202]
    with pytest.raises(ValueError, match="Multiple customer identifier columns"):
        canonicalize_client_identifiers(source)
