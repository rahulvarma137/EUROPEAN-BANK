import pandas as pd
import pytest

from scripts.statistical_revalidation import analyse, bh_adjust, newcombe_difference_ci


def test_bh_adjust_is_monotonic_in_ranked_order():
    adjusted = bh_adjust([0.03, 0.001, 0.02, 0.5])
    assert all(0 <= x <= 1 for x in adjusted)
    assert adjusted[1] <= adjusted[2] <= adjusted[0] <= adjusted[3]


def test_bh_adjust_rejects_invalid_p_values():
    with pytest.raises(ValueError, match="finite and between"):
        bh_adjust([0.2, float("nan")])


def test_newcombe_interval_contains_observed_difference():
    ci = newcombe_difference_ci(26, 100, 12, 100)
    assert ci[0] < 14 < ci[1]


def test_analysis_detects_expected_groups_and_adds_confidence_intervals():
    df = pd.DataFrame({
        "Exited": [0,1,0,1,0,1,0,1,0,1,0,1],
        "IsActiveMember": [1,1,0,0,1,1,0,0,1,1,0,0],
        "Geography": ["France","France","Germany","Germany","Spain","Spain","France","Germany","Spain","France","Germany","Spain"],
        "Gender": ["F","M","F","M","F","M","F","M","F","M","F","M"],
        "NumOfProducts": [1,1,2,2,3,3,1,2,2,1,3,2],
        "Age": [22,30,40,50,60,70,35,45,28,52,62,42],
        "HasCrCard": [1,1,0,0,1,0,1,0,1,0,1,0],
    })
    result = analyse(df)
    assert result["rows"] == 12
    assert set(result["tests"]["Geography"]["groups"][i]["group"] for i in range(3)) == {"France","Germany","Spain"}
    assert "newcombe_95ci_pp" in result["tests"]["activity_inactive_vs_active"]
    for dimension in ["IsActiveMember", "Geography", "Gender", "NumOfProducts", "AgeBand", "HasCrCard"]:
        for group in result["tests"][dimension]["groups"]:
            assert len(group["wilson_95ci_pct"]) == 2
            assert len(group["newcombe_95ci_vs_rest_pp"]) == 2
            assert "fdr_bh_p" in group
            assert "rest_churn_rate_pct" in group
            assert "difference_vs_rest_pp" in group
            assert len(group["newcombe_95ci_vs_rest_pp"]) == 2
            assert 0 <= group["one_vs_rest_p"] <= 1
            assert group["one_vs_rest_test_method"] in {"Fisher exact", "two-proportion z-test"}
            assert 0 <= group["fdr_bh_p"] <= 1


def test_activity_comparison_uses_supplied_data_not_fixed_dataset_counts():
    df = pd.DataFrame({
        "Exited": [0,1,0,1,0,0,1,0],
        "IsActiveMember": [1,1,1,0,0,0,0,0],
        "Geography": ["A","A","B","B","C","C","A","B"],
        "Gender": ["F","M","F","M","F","M","F","M"],
        "NumOfProducts": [1,2,1,2,1,2,3,3],
        "Age": [22,30,40,50,60,70,35,45],
        "HasCrCard": [1,1,0,0,1,0,1,0],
    })
    result = analyse(df)
    comparison = result["tests"]["activity_inactive_vs_active"]
    assert comparison["inactive_customers"] == 5
    assert comparison["active_customers"] == 3
    assert comparison["difference_pp"] == pytest.approx(6.6666667)


def test_rejects_missing_analysis_values():
    df = pd.DataFrame({
        "Exited": [0], "IsActiveMember": [1], "Geography": [None],
        "Gender": ["F"], "NumOfProducts": [1], "Age": [30], "HasCrCard": [1],
    })
    with pytest.raises(ValueError, match="missing values"):
        analyse(df)



def test_sparse_subgroups_use_fisher_exact_test():
    df = pd.DataFrame({
        "Exited": [0, 1, 0, 1, 0, 1, 0, 1],
        "IsActiveMember": [0, 0, 1, 1, 0, 0, 1, 1],
        "Geography": ["A", "A", "B", "B", "A", "A", "B", "B"],
        "Gender": ["F", "M", "F", "M", "F", "M", "F", "M"],
        "NumOfProducts": [1, 1, 2, 2, 1, 1, 2, 2],
        "Age": [20, 30, 40, 50, 60, 70, 35, 45],
        "HasCrCard": [0, 1, 0, 1, 0, 1, 0, 1],
    })
    result = analyse(df)
    methods = {
        group["one_vs_rest_test_method"]
        for groups in result["tests"].values()
        if isinstance(groups, dict) and "groups" in groups
        for group in groups["groups"]
    }
    assert "Fisher exact" in methods


def test_non_binary_activity_flag_is_rejected():
    df = pd.DataFrame({
        "Exited": [0, 1, 0, 1],
        "IsActiveMember": [0, 1, 2, 0],
        "Geography": ["A", "A", "B", "B"],
        "Gender": ["F", "M", "F", "M"],
        "NumOfProducts": [1, 2, 1, 2],
        "Age": [20, 30, 40, 50],
        "HasCrCard": [0, 1, 0, 1],
    })
    with pytest.raises(ValueError, match="IsActiveMember must be binary"):
        analyse(df)


def test_newcombe_interval_rejects_invalid_counts_and_alpha():
    with pytest.raises(ValueError, match="Success counts"):
        newcombe_difference_ci(11, 10, 1, 5)
    with pytest.raises(ValueError, match="alpha"):
        newcombe_difference_ci(2, 10, 1, 10, alpha=1.0)
