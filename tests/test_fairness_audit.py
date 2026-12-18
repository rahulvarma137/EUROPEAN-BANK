from scripts.fairness_audit import subgroup_metrics, metric_gaps

def test_subgroup_metrics_confusion_counts():
    frame={"y":[1,1,0,0],"pred":[1,0,1,0],"prob":[.9,.4,.6,.1]}
    import pandas as pd
    result=subgroup_metrics(pd.DataFrame(frame))
    assert (result["tp"],result["fp"],result["tn"],result["fn"]) == (1,1,1,1)
    assert result["recall_tpr"] == 0.5
    assert result["fpr"] == 0.5

def test_metric_gap_is_max_minus_min():
    groups={"A":{"selection_rate":.1},"B":{"selection_rate":.3}}
    assert metric_gaps(groups)["selection_rate"]["max_minus_min"] == .2

def test_single_group_has_zero_gap():
    groups={"A":{"selection_rate":.25}}
    assert metric_gaps(groups)["selection_rate"]["max_minus_min"] == 0.0
