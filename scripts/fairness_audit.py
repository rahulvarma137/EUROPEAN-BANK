"""Subgroup fairness audit for the European Bank churn model (aggregate output only)."""
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

NUMERIC=["CreditScore","Age","Tenure","Balance","NumOfProducts","HasCrCard","IsActiveMember","EstimatedSalary"]
CATEGORICAL=["Geography","Gender"]
FEATURES=NUMERIC+CATEGORICAL

def subgroup_metrics(frame):
    y=frame["y"].to_numpy(); pred=frame["pred"].to_numpy()
    tp=int(((y==1)&(pred==1)).sum()); fp=int(((y==0)&(pred==1)).sum())
    tn=int(((y==0)&(pred==0)).sum()); fn=int(((y==1)&(pred==0)).sum())
    return {"n":len(frame),"actual_positive_rate":float(y.mean()),"selection_rate":float(pred.mean()),
      "accuracy":float((y==pred).mean()),"precision":float(tp/(tp+fp)) if tp+fp else None,
      "recall_tpr":float(tp/(tp+fn)) if tp+fn else None,"fpr":float(fp/(fp+tn)) if fp+tn else None,
      "specificity":float(tn/(tn+fp)) if tn+fp else None,
      "roc_auc":float(roc_auc_score(y,frame["prob"])) if len(np.unique(y))==2 else None,
      "tp":tp,"fp":fp,"tn":tn,"fn":fn}

def metric_gaps(groups):
    out={}
    for metric in ["selection_rate","recall_tpr","fpr","precision","roc_auc"]:
        vals=[v[metric] for v in groups.values() if v[metric] is not None]
        out[metric]={"max_minus_min":float(max(vals)-min(vals)) if vals else None,
                     "min":float(min(vals)) if vals else None,"max":float(max(vals)) if vals else None}
    return out

def run_audit(csv_path, output_path):
    df=pd.read_csv(csv_path)
    X=df[FEATURES]; y=df["Exited"].astype(int)
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
    prep=ColumnTransformer([
      ("num",Pipeline([("imputer",SimpleImputer(strategy="median"))]),NUMERIC),
      ("cat",Pipeline([("imputer",SimpleImputer(strategy="most_frequent")),
                       ("onehot",OneHotEncoder(handle_unknown="ignore"))]),CATEGORICAL)])
    A=prep.fit_transform(Xtr); B=prep.transform(Xte)
    model=RandomForestClassifier(n_estimators=200,min_samples_leaf=2,
      class_weight="balanced_subsample",random_state=42,n_jobs=1).fit(A,ytr)
    scored=Xte[["Gender","Geography","Age"]].copy()
    scored["y"]=yte.to_numpy()
    scored["prob"]=model.predict_proba(B)[:,1]
    scored["pred"]=(scored["prob"]>=.5).astype(int)
    scored["AgeGroup"]=pd.cut(scored["Age"],bins=[17,25,35,45,55,65,120],
      labels=["18-25","26-35","36-45","46-55","56-65","66+"],include_lowest=True)
    overall=subgroup_metrics(scored)
    groups={}
    gaps={}
    for col in ["Gender","Geography","AgeGroup"]:
        groups[col]={str(k):subgroup_metrics(g) for k,g in scored.groupby(col,observed=True)}
        gaps[col]=metric_gaps(groups[col])
    result={"phase":"15.8","dataset_rows":len(df),"train_rows":len(Xtr),"test_rows":len(Xte),
      "split":{"test_size":.2,"random_state":42,"stratified":True},
      "model":{"type":"RandomForestClassifier","n_estimators":200,"min_samples_leaf":2,
        "class_weight":"balanced_subsample","random_state":42,"decision_threshold":.5},
      "overall":overall,"groups":groups,"gaps":gaps,
      "notes":["Threshold-dependent metrics use predicted probability >= 0.50.",
        "ROC-AUC is threshold-independent.","Small subgroup counts can make rates unstable.",
        "Observed differences are descriptive, not causal and not a standalone legal fairness determination.",
        "No customer-level rows or identifiers are included."]}
    Path(output_path).parent.mkdir(parents=True,exist_ok=True)
    Path(output_path).write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--input",required=True)
    p.add_argument("--output",default="reports/generated/phase_15_8_fairness_results.json")
    a=p.parse_args(); print(json.dumps(run_audit(a.input,a.output),indent=2))
