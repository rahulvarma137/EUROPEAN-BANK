"""Unit tests for calibration/threshold helper functions."""
import numpy as np
from scripts.calibration_threshold_optimization import threshold_metrics

def test_threshold_metrics_perfect_predictions():
    result=threshold_metrics([0,0,1,1],[.1,.2,.8,.9],.5)
    assert result["tp"]==2 and result["tn"]==2
    assert result["fp"]==0 and result["fn"]==0
    assert result["precision"]==1.0 and result["recall"]==1.0

def test_lower_threshold_increases_or_preserves_recall():
    y=[0,0,1,1]
    p=[.15,.35,.45,.75]
    low=threshold_metrics(y,p,.3)
    high=threshold_metrics(y,p,.6)
    assert low["recall"]>=high["recall"]

def test_threshold_validation_outputs_counts():
    result=threshold_metrics([0,1,0,1],[.2,.7,.8,.4],.5)
    assert sum(result[k] for k in ("tn","fp","fn","tp"))==4
    assert 0<=result["f1"]<=1
