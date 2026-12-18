"""Leakage-aware baseline churn model revalidation for European Bank."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score, brier_score_loss, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TARGET="Exited"
NUMERIC=["CreditScore","Age","Tenure","Balance","NumOfProducts","HasCrCard","IsActiveMember","EstimatedSalary"]
CATEGORICAL=["Geography","Gender"]
FEATURES=NUMERIC+CATEGORICAL

def make_preprocessor(scale_numeric=False):
    steps=[("imputer",SimpleImputer(strategy="median"))]
    if scale_numeric: steps.append(("scaler",StandardScaler()))
    numeric=Pipeline(steps)
    categorical=Pipeline([("imputer",SimpleImputer(strategy="most_frequent")),("onehot",OneHotEncoder(handle_unknown="ignore"))])
    return ColumnTransformer([("numeric",numeric,NUMERIC),("categorical",categorical,CATEGORICAL)])

def metric_bundle(y_true,probabilities,threshold=0.5):
    pred=(np.asarray(probabilities)>=threshold).astype(int)
    tn,fp,fn,tp=confusion_matrix(y_true,pred,labels=[0,1]).ravel()
    return {"threshold":float(threshold),"accuracy":float(accuracy_score(y_true,pred)),
      "precision_churn":float(precision_score(y_true,pred,zero_division=0)),
      "recall_churn":float(recall_score(y_true,pred,zero_division=0)),
      "f1_churn":float(f1_score(y_true,pred,zero_division=0)),
      "roc_auc":float(roc_auc_score(y_true,probabilities)),
      "average_precision":float(average_precision_score(y_true,probabilities)),
      "brier_score":float(brier_score_loss(y_true,probabilities)),
      "confusion_matrix":{"tn":int(tn),"fp":int(fp),"fn":int(fn),"tp":int(tp)}}

def run_revalidation(df):
    missing=[c for c in FEATURES+[TARGET] if c not in df.columns]
    if missing: raise ValueError(f"Missing required columns: {missing}")
    data=df[FEATURES+[TARGET]].copy()
    if not set(data[TARGET].dropna().unique()).issubset({0,1}): raise ValueError("Target Exited must contain only 0/1")
    if data[TARGET].isna().any(): raise ValueError("Target Exited contains missing values")
    X,y=data[FEATURES],data[TARGET].astype(int)
    X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=0.20,random_state=42,stratify=y)
    cv=StratifiedKFold(n_splits=3,shuffle=True,random_state=42)
    models={
      "logistic_regression":Pipeline([("preprocess",make_preprocessor(True)),("model",LogisticRegression(max_iter=2000,class_weight="balanced",random_state=42))]),
      "random_forest":Pipeline([("preprocess",make_preprocessor()),("model",RandomForestClassifier(n_estimators=400,min_samples_leaf=2,class_weight="balanced_subsample",random_state=42,n_jobs=-1))])}
    results={}
    for name,model in models.items():
        scores=cross_val_score(model,X_train,y_train,cv=cv,scoring="roc_auc",n_jobs=1)
        model.fit(X_train,y_train)
        results[name]={"test":metric_bundle(y_test,model.predict_proba(X_test)[:,1]),
          "train_cv_3fold_roc_auc":{"fold_scores":[float(v) for v in scores],"mean":float(scores.mean()),"std":float(scores.std(ddof=1))}}
    return {"dataset_rows":int(len(df)),"target_churn_rate_pct":float(y.mean()*100),
      "split":{"method":"stratified holdout","test_size":0.20,"random_state":42,"train_rows":int(len(X_train)),"test_rows":int(len(X_test))},
      "features":FEATURES,"excluded_columns":["CustomerId","Surname","Year"],
      "preprocessing":"Median numeric imputation; most-frequent categorical imputation; one-hot encoding; scaling for logistic regression only; fitted inside Pipeline.",
      "validation":"3-fold stratified CV on training partition only; final metrics on untouched holdout partition.",
      "models":results,"historical_reference":{"accuracy":0.8375,"roc_auc":0.8595,"recall_churn":0.7076,"f1_churn":0.6393,"cv_roc_auc":0.8569},
      "historical_metrics_reproduced":False,
      "limitations":"New reproducible baseline, not the historical model: its code, split, features, threshold and fitted artifact were unavailable."}

def main():
    p=argparse.ArgumentParser(); p.add_argument("csv",type=Path); p.add_argument("--output",type=Path,required=True); a=p.parse_args()
    result=run_revalidation(pd.read_csv(a.csv)); a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__": main()
