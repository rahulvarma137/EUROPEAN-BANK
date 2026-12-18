"""Probability calibration and exploratory threshold analysis for churn modelling."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score, brier_score_loss, confusion_matrix,
    f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

NUMERIC=["CreditScore","Age","Tenure","Balance","NumOfProducts","HasCrCard","IsActiveMember","EstimatedSalary"]
CATEGORICAL=["Geography","Gender"]
FEATURES=NUMERIC+CATEGORICAL

def threshold_metrics(y_true, probabilities, threshold):
    y=np.asarray(y_true,dtype=int); p=np.asarray(probabilities,dtype=float)
    pred=(p>=float(threshold)).astype(int)
    tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    return {"threshold":float(threshold),"accuracy":float(accuracy_score(y,pred)),
      "precision":float(precision_score(y,pred,zero_division=0)),
      "recall":float(recall_score(y,pred,zero_division=0)),
      "f1":float(f1_score(y,pred,zero_division=0)),
      "specificity":float(tn/(tn+fp)) if tn+fp else 0.0,
      "tn":int(tn),"fp":int(fp),"fn":int(fn),"tp":int(tp)}

def run_analysis(csv_path):
    df=pd.read_csv(csv_path)
    missing=sorted(set(FEATURES+["Exited"])-set(df.columns))
    if missing: raise ValueError(f"Missing required columns: {missing}")
    if df["Exited"].isna().any() or not set(df["Exited"].unique()).issubset({0,1}):
        raise ValueError("Exited must be non-null binary 0/1")
    X=df[FEATURES]; y=df["Exited"].astype(int)
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
    prep=ColumnTransformer([
      ("num",SimpleImputer(strategy="median"),NUMERIC),
      ("cat",Pipeline([("imputer",SimpleImputer(strategy="most_frequent")),
                       ("onehot",OneHotEncoder(handle_unknown="ignore"))]),CATEGORICAL)])
    base=Pipeline([("preprocess",prep),("model",RandomForestClassifier(
      n_estimators=400,min_samples_leaf=2,class_weight="balanced_subsample",
      random_state=42,n_jobs=-1))])
    base.fit(Xtr,ytr)
    raw=base.predict_proba(Xte)[:,1]
    calibrated=CalibratedClassifierCV(base,method="sigmoid",
      cv=StratifiedKFold(n_splits=3,shuffle=True,random_state=42),n_jobs=-1)
    calibrated.fit(Xtr,ytr)
    prob=calibrated.predict_proba(Xte)[:,1]
    grid=[threshold_metrics(yte,prob,t) for t in np.round(np.arange(.10,.901,.01),2)]
    best=max(grid,key=lambda item:(item["f1"],item["precision"],item["threshold"]))
    frac,mean=calibration_curve(yte,prob,n_bins=10,strategy="quantile")
    return {"phase":"15.9","dataset_rows":int(len(df)),"train_rows":int(len(Xtr)),
      "test_rows":int(len(Xte)),"holdout_churn_rate":float(yte.mean()),
      "model":"RandomForestClassifier(n_estimators=400,min_samples_leaf=2,class_weight=balanced_subsample,random_state=42)",
      "calibration":{"method":"sigmoid (Platt scaling)","fit":"3-fold stratified CV on training partition",
        "raw_brier":float(brier_score_loss(yte,raw)),
        "calibrated_brier":float(brier_score_loss(yte,prob)),
        "raw_roc_auc":float(roc_auc_score(yte,raw)),
        "calibrated_roc_auc":float(roc_auc_score(yte,prob)),
        "quantile_bins":[{"mean_predicted_probability":float(m),"observed_churn_rate":float(f)} for m,f in zip(mean,frac)]},
      "threshold_0_50":threshold_metrics(yte,prob,.50),
      "exploratory_best_f1_threshold":best,
      "threshold_sweep_summary":[threshold_metrics(yte,prob,t) for t in (.20,.25,.30,.31,.35,.40,.50,.60)],
      "selection_warning":"The exploratory best threshold is selected on the reported holdout and is therefore optimistic. For deployment, choose the threshold on a separate validation set using explicit business costs, then evaluate once on a final untouched test set.",
      "privacy_note":"Only aggregate metrics are emitted; customer identifiers and row-level predictions are excluded."}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--input",required=True)
    parser.add_argument("--output",default="reports/generated/phase_15_9_calibration_threshold_results.json")
    args=parser.parse_args()
    result=run_analysis(args.input)
    Path(args.output).parent.mkdir(parents=True,exist_ok=True)
    Path(args.output).write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__": main()
