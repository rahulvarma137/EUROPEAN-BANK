import pandas as pd
import pytest
from scripts.revalidate_master_features import build_features, aggregate_report

@pytest.fixture
def sample():
    return pd.DataFrame({
        "Balance": [100.0, 200.0, 300.0, 400.0],
        "EstimatedSalary": [1000.0, 2000.0, 3000.0, 4000.0],
        "CreditScore": [500, 600, 700, 800],
        "IsActiveMember": [0, 1, 0, 1],
        "NumOfProducts": [1, 2, 3, 4],
        "Tenure": [1, 2, 3, 4],
    })

def test_reconstructs_expected_features(sample):
    result = build_features(sample)
    assert result["RSI"].tolist() == [10, 80, 30, 100]
    assert result["EngagementScore"].tolist() == [12, 74, 36, 88]
    assert set(result["CustomerValueSegment"].astype(str)) == {"Low", "Moderate", "High", "Premium"}
    assert result["FinancialValueScore"].between(0, 1).all()

def test_rejects_missing_feature_input(sample):
    sample.loc[0, "Balance"] = float("nan")
    with pytest.raises(ValueError, match="missing values"):
        build_features(sample)

def test_report_does_not_claim_rsi_segment_validation(sample):
    report = aggregate_report(sample)
    assert report["checks"]["rsi_segment_thresholds_verified"] is False
    assert report["checks"]["historical_master_row_level_match_verified"] is False
