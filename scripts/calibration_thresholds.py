"""Calibration and threshold analysis with a validation-selected threshold."""
import argparse, json
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (roc_auc_score,brier_score_loss,accuracy_score,precision_score,recall_score,f1_score,confusion_matrix)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
NUMERIC=["CreditScore","Age","Tenure","Balance","NumOfProducts","HasCrCard","IsActiveMember","EstimatedSalary"]
CATEGORICAL=["Geography","Gender"]; FEATURES=NUMERIC+CATEGORICAL

def choose_threshold(y_true, probabilities, thresholds=None):
    if thresholds is None: thresholds=np.round(np.arange(.10,.901,.01),2)
    rows=[]
    for threshold in thresholds:
        pred=(np.asarray(probabilities)>=threshold).astype(int)
        rows.append({"threshold":float(threshold),"precision":float(precision_score(y_true,pred,zero_division=0)),
          "recall":float(recall_score(y_true,pred,zero_division=0)),"f1":float(f1_score(y_true,pred,zero_division=0)),
          "accuracy":float(accuracy_score(y_true,pred)),"predicted_positive_rate":float(pred.mean())})
    return max(rows,key=lambda r:(r["f1"],-r["threshold"])),rows

def threshold_metrics(y_true, probabilities, threshold):
    pred=(np.asarray(probabilities)>=threshold).astype(int)
    tn,fp,fn,tp=confusion_matrix(y_true,pred,labels=[0,1]).ravel()
    return {"threshold":float(threshold),"accuracy":float(accuracy_score(y_true,pred)),
      "precision":float(precision_score(y_true,pred,zero_division=0)),"recall":float(recall_score(y_true,pred,zero_division=0)),
      "f1":float(f1_score(y_true,pred,zero_division=0)),"predicted_positive_rate":float(pred.mean()),
      "tp":int(tp),"fp":int(fp),"tn":int(tn),"fn":int(fn)}

def run_calibration(csv_path, output_path):
    df=pd.read_csv(csv_path); missing=sorted(set(FEATURES+["Exited"])-set(df.columns))
    if missing: raise ValueError(f"Missing required columns: {missing}")
    X,y=df[FEATURES],df["Exited"].astype(int)
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
    Xfit,Xval,yfit,yval=train_test_split(Xtr,ytr,test_size=.25,random_state=43,stratify=ytr)
    prep=ColumnTransformer([
      ("num",Pipeline([("imputer",SimpleImputer(strategy="median"))]),NUMERIC),
      ("cat",Pipeline([("imputer",SimpleImputer(strategy="most_frequent")),("onehot",OneHotEncoder(handle_unknown="ignore"))]),CATEGORICAL)])
    A=prep.fit_transform(Xfit); V=prep.transform(Xval); T=prep.transform(Xte)
    model=RandomForestClassifier(n_estimators=200,min_samples_leaf=2,class_weight="balanced_subsample",random_state=42,n_jobs=1).fit(A,yfit)
    pval=model.predict_proba(V)[:,1]; ptest=model.predict_proba(T)[:,1]
    best,grid=choose_threshold(yval,pval)
    edges=np.unique(np.quantile(ptest,np.linspace(0,1,11))); bins=[]; yt=np.asarray(yte)
    for i in range(len(edges)-1):
        mask=(ptest>=edges[i])&((ptest<edges[i+1]) if i<len(edges)-2 else (ptest<=edges[i+1]))
        if mask.any(): bins.append({"predicted_mean":float(ptest[mask].mean()),"observed_rate":float(yt[mask].mean()),"n":int(mask.sum())})
    result={"phase":"15.9","dataset_rows":int(len(df)),
      "split":{"outer_test_size":.2,"outer_random_state":42,"threshold_validation_fraction_of_train":.25,"inner_random_state":43},
      "model":{"type":"RandomForestClassifier","n_estimators":200,"min_samples_leaf":2,"class_weight":"balanced_subsample","random_state":42},
      "calibration_test":{"roc_auc":float(roc_auc_score(yte,ptest)),"brier_score":float(brier_score_loss(yte,ptest)),
        "mean_predicted_probability":float(ptest.mean()),"observed_churn_rate":float(yte.mean()),"quantile_bins":bins},
      "threshold_selection":"Maximum validation F1 on 0.10..0.90 grid at 0.01 increments; evaluated on untouched outer test set.",
      "validation_best_threshold":best,"test_at_0_50":threshold_metrics(yte,ptest,.5),
      "test_at_validation_selected_threshold":threshold_metrics(yte,ptest,best["threshold"]),
      "validation_threshold_grid":grid,
      "cautions":["Threshold selected on validation data, not test data.","Threshold is a decision policy, not a calibrated probability.",
        "Lower threshold increases recall but can increase false positives.","No customer-level predictions or identifiers are stored."]}
    Path(output_path).parent.mkdir(parents=True,exist_ok=True); Path(output_path).write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--input",required=True); p.add_argument("--output",default="reports/generated/phase_15_9_calibration_results.json")
    a=p.parse_args(); print(json.dumps(run_calibration(a.input,a.output),indent=2))
