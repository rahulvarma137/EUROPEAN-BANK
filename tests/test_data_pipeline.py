import numpy as np
import pandas as pd
import pytest

from src.data_pipeline import REQUIRED, prepare


@pytest.fixture
def source_data():
    rows = 8
    return pd.DataFrame({
        "Year": [2025] * rows,
        "CreditScore": [600 + 10 * i for i in range(rows)],
        "Geography": ["France", "Germany", "Spain", "France", "Germany", "Spain", "France", "Germany"],
        "Gender": ["Female", "Male"] * 4,
        "Age": [22, 31, 42, 53, 64, 75, 36, 47],
        "Tenure": list(range(rows)),
        "Balance": [1000.0 * (i + 1) for i in range(rows)],
        "NumOfProducts": [1, 2, 3, 4, 1, 2, 3, 2],
        "HasCrCard": [0, 1] * 4,
        "IsActiveMember": [1, 0] * 4,
        "EstimatedSalary": [20000.0 + 5000 * i for i in range(rows)],
        "Exited": [0, 1] * 4,
    })


def test_prepare_derives_expected_features_without_mutating_source(source_data):
    original = source_data.copy(deep=True)
    result, q75 = prepare(source_data)

    assert result.shape == (8, 22)
    assert source_data.equals(original)
    assert set(REQUIRED).issubset(result.columns)
    assert q75 == pytest.approx(source_data["Balance"].quantile(0.75))
    expected_score = (
        0.50 * source_data["Balance"].rank(pct=True, method="average")
        + 0.30 * source_data["EstimatedSalary"].rank(pct=True, method="average")
        + 0.20 * source_data["CreditScore"].rank(pct=True, method="average")
    )
    assert result["FinancialValueScore"].tolist() == pytest.approx(expected_score.tolist())
    assert result["FinancialValueScore"].between(0, 1).all()
    assert result["RSI"].tolist() == (
        60 * source_data["IsActiveMember"] + 10 * source_data["NumOfProducts"]
    ).tolist()
    assert result["EngagementScore"].tolist() == (
        50 * source_data["IsActiveMember"]
        + 10 * source_data["NumOfProducts"].clip(upper=3)
        + 2 * source_data["Tenure"]
    ).tolist()
    assert set(result["ActivityStatus"]) == {"Active", "Inactive"}
    assert set(result["ExitStatus"]) == {"Exited", "Retained"}
    assert set(result["CustomerValueSegment"]) == {"Low", "Moderate", "High", "Premium"}


def test_prepare_rejects_missing_required_column(source_data):
    with pytest.raises(ValueError, match="Required source columns"):
        prepare(source_data.drop(columns=["Geography"]))


def test_prepare_rejects_missing_values(source_data):
    source_data.loc[0, "Balance"] = np.nan
    with pytest.raises(ValueError, match="missing values"):
        prepare(source_data)


def test_prepare_allows_identical_analytical_profiles_for_distinct_customers(source_data):
    # Customer IDs are intentionally absent from the analytics frame. Two people
    # can therefore have identical measured attributes and still be valid records.
    source_data.loc[1] = source_data.loc[0]
    result, _ = prepare(source_data)
    assert len(result) == len(source_data)
    assert result.iloc[0][REQUIRED].equals(result.iloc[1][REQUIRED])


def test_prepare_accepts_client_reporting_years(source_data):
    source_data.loc[0, "Year"] = 2024
    result, _ = prepare(source_data)
    assert set(result["Year"]) == {2024, 2025}


def test_prepare_rejects_invalid_binary_values(source_data):
    source_data.loc[0, "Exited"] = 2
    with pytest.raises(ValueError, match="Exited must contain only 0/1"):
        prepare(source_data)


def test_prepare_rejects_non_finite_numeric_values(source_data):
    source_data.loc[0, "Balance"] = np.inf
    with pytest.raises(ValueError, match="non-numeric or non-finite"):
        prepare(source_data)



def test_financial_value_score_is_a_weighted_sample_percentile_proxy(source_data):
    from src.data_pipeline import FINANCIAL_VALUE_WEIGHTS

    result, _ = prepare(source_data)
    assert FINANCIAL_VALUE_WEIGHTS == {
        "Balance": 0.50,
        "EstimatedSalary": 0.30,
        "CreditScore": 0.20,
    }
    assert sum(FINANCIAL_VALUE_WEIGHTS.values()) == pytest.approx(1.0)
    expected = sum(
        weight * source_data[column].rank(pct=True, method="average")
        for column, weight in FINANCIAL_VALUE_WEIGHTS.items()
    )
    assert result["FinancialValueScore"].tolist() == pytest.approx(expected.tolist())
    assert result["FinancialValueScore"].between(0, 1).all()


def test_financial_value_score_handles_tied_attribute_values(source_data):
    source_data["Balance"] = [1000, 1000, 3000, 3000, 5000, 5000, 7000, 7000]
    result, _ = prepare(source_data)
    assert result["FinancialValueScore"].notna().all()
    assert result["FinancialValueScore"].between(0, 1).all()


@pytest.mark.parametrize(
    ("column", "bad_value", "message"),
    [
        ("Age", 17, "Age must be between 18 and 120"),
        ("Age", 121, "Age must be between 18 and 120"),
        ("CreditScore", 1001, "CreditScore must be between 0 and 1000"),
        ("Tenure", -1, "Tenure cannot be negative"),
        ("Balance", -0.01, "Balance cannot be negative"),
        ("EstimatedSalary", -1, "EstimatedSalary cannot be negative"),
        ("NumOfProducts", 0, "NumOfProducts must be a positive whole number"),
        ("NumOfProducts", 1.5, "NumOfProducts must be a positive whole number"),
        ("Year", 2025.5, "Year must contain whole-number reporting years"),
    ],
)
def test_prepare_rejects_invalid_banking_attribute_ranges(source_data, column, bad_value, message):
    source_data.loc[0, column] = bad_value
    with pytest.raises(ValueError, match=message):
        prepare(source_data)
