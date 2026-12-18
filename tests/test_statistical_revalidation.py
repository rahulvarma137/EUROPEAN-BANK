import pandas as pd
import pytest
from scripts.statistical_revalidation import analyse, bh_adjust

def test_bh_adjust_is_monotonic_in_ranked_order():
    adjusted = bh_adjust([0.03, 0.001, 0.02, 0.5])
    assert all(0 <= x <= 1 for x in adjusted)
    assert adjusted[1] <= adjusted[2] <= adjusted[0] <= adjusted[3]

def test_analysis_detects_expected_groups():
    df = pd.DataFrame({
        "Exited":[0,1,0,1,0,1,0,1],
        "IsActiveMember":[1,1,0,0,1,1,0,0],
        "Geography":["France","France","Germany","Germany","Spain","Spain","France","Germany"],
        "Gender":["F","M","F","M","F","M","F","M"],
        "NumOfProducts":[1,1,2,2,3,3,1,2],
        "Age":[22,30,40,50,60,70,35,45],
        "HasCrCard":[1,1,0,0,1,0,1,0],
    })
    result = analyse(df)
    assert result["rows"] == 8
    assert set(result["tests"]["Geography"]["groups"][i]["group"] for i in range(3)) == {"France","Germany","Spain"}
    assert "newcombe_95ci_pp" in result["tests"]["activity_inactive_vs_active"]

def test_rejects_missing_analysis_values():
    df = pd.DataFrame({"Exited":[0], "IsActiveMember":[1], "Geography":[None], "Gender":["F"],
        "NumOfProducts":[1], "Age":[30], "HasCrCard":[1]})
    with pytest.raises(ValueError, match="missing values"):
        analyse(df)
