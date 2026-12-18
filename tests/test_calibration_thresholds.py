from scripts.calibration_thresholds import choose_threshold, threshold_metrics

def test_threshold_selection():
    best, rows = choose_threshold([0,0,1,1], [0.1,0.4,0.6,0.9], [0.5])
    assert best["threshold"] == 0.5 and best["f1"] == 1.0 and len(rows) == 1

def test_confusion_matrix_counts():
    r = threshold_metrics([0,0,1,1], [0.2,0.8,0.7,0.1], 0.5)
    assert (r["tp"],r["fp"],r["tn"],r["fn"]) == (1,1,1,1)

def test_lower_threshold_predicts_at_least_as_many_positives():
    y=[0,0,1,1]; p=[0.2,0.4,0.6,0.8]
    assert threshold_metrics(y,p,.3)["predicted_positive_rate"] >= threshold_metrics(y,p,.7)["predicted_positive_rate"]
