import pandas as pd
import pytest
from scripts.ml_revalidation import metric_bundle, run_revalidation

def test_metric_bundle_counts_and_scores():
    result=metric_bundle([0,0,1,1],[0.1,0.8,0.7,0.9],threshold=0.5)
    assert result["confusion_matrix"]=={"tn":1,"fp":1,"fn":0,"tp":2}
    assert result["recall_churn"]==1.0
    assert 0<=result["roc_auc"]<=1

def test_requires_all_features():
    with pytest.raises(ValueError,match="Missing required columns"):
        run_revalidation(pd.DataFrame({"Exited":[0,1]}))

def test_rejects_non_binary_target():
    rows=[]
    for i in range(30):
        rows.append({"CreditScore":600,"Age":30+i,"Tenure":3,"Balance":1000+i,"NumOfProducts":1,
          "HasCrCard":1,"IsActiveMember":i%2,"EstimatedSalary":50000+i,"Geography":"France",
          "Gender":"Female","Exited":2 if i==0 else i%2})
    with pytest.raises(ValueError,match="only 0/1"):
        run_revalidation(pd.DataFrame(rows))
