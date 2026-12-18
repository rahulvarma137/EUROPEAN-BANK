import numpy as np
import pandas as pd
import pytest

from src.project_kpis import calculate_project_kpis


def sample():
    return pd.DataFrame({
        "IsActiveMember": [1, 1, 0, 0, 1, 0, 1, 0],
        "NumOfProducts": [2, 1, 1, 2, 3, 1, 2, 4],
        "Balance": [10, 20, 30, 40, 50, 60, 70, 80],
        "HasCrCard": [1, 0, 1, 0, 1, 0, 1, 0],
        "Exited": [0, 1, 1, 0, 0, 1, 0, 0],
    })


def test_returns_all_five_project_kpis():
    result = calculate_project_kpis(sample())
    assert set([
        "engagement_retention_ratio",
        "product_depth_index",
        "high_balance_disengagement_rate_pct",
        "credit_card_stickiness_score_pp",
        "relationship_strength_index_mean",
    ]).issubset(result)
    assert result["high_balance_customers"] == 2
    assert result["high_balance_threshold"] == 62.5
    assert result["high_balance_inactive_customers"] == 1
    assert result["high_balance_disengagement_rate_pct"] == 50.0


def test_missing_columns_rejected():
    with pytest.raises(ValueError, match="Missing KPI columns"):
        calculate_project_kpis(pd.DataFrame({"Exited": [0]}))


def test_missing_values_rejected():
    df = sample()
    df.loc[0, "Balance"] = np.nan
    with pytest.raises(ValueError, match="missing values"):
        calculate_project_kpis(df)


def test_invalid_binary_values_rejected():
    df = sample()
    df.loc[0, "HasCrCard"] = 2
    with pytest.raises(ValueError, match="HasCrCard"):
        calculate_project_kpis(df)


def test_empty_data_rejected():
    with pytest.raises(ValueError, match="empty dataset"):
        calculate_project_kpis(sample().iloc[0:0])



def test_high_balance_threshold_uses_reference_population():
    full = sample()
    filtered = full[full["Balance"].ge(50)].copy()
    result = calculate_project_kpis(filtered, reference_df=full)
    assert result["high_balance_threshold"] == 62.5
    assert result["high_balance_customers"] == 2
    assert result["high_balance_inactive_customers"] == 1
    assert result["high_balance_disengagement_rate_pct"] == 50.0
