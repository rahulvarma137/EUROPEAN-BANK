"""Aggregate-only model explainability for the European Bank retention project."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

NUMERIC = ["CreditScore", "Age", "Tenure", "Balance", "NumOfProducts", "HasCrCard", "IsActiveMember", "EstimatedSalary"]
CATEGORICAL = ["Geography", "Gender"]
FEATURES = NUMERIC + CATEGORICAL

def aggregate_transformed_importance(names, values):
    """Aggregate one-hot encoded columns back to their original source feature."""
    totals = {}
    for name, value in zip(names, values):
        source = name.split("__", 1)[-1]
        for category in CATEGORICAL:
            if source.startswith(category + "_"):
                source = category
                break
        totals[source] = totals.get(source, 0.0) + float(value)
    return dict(sorted(totals.items(), key=lambda item: item[1], reverse=True))

def run_explainability(csv_path: str, output_path: str, shap_sample_size: int = 200):
    data = pd.read_csv(csv_path)
    required = FEATURES + ["Exited"]
    missing = sorted(set(required) - set(data.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    X, y = data[FEATURES], data["Exited"].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    preprocessor = ColumnTransformer([
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median"))]), NUMERIC),
        ("cat", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")),
                          ("onehot", OneHotEncoder(handle_unknown="ignore"))]), CATEGORICAL),
    ])
    X_train_t = preprocessor.fit_transform(X_train)
    X_test_t = preprocessor.transform(X_test)
    model = RandomForestClassifier(
        n_estimators=200, min_samples_leaf=2, class_weight="balanced_subsample",
        random_state=42, n_jobs=1
    )
    model.fit(X_train_t, y_train)
    names = preprocessor.get_feature_names_out()
    native = aggregate_transformed_importance(names, model.feature_importances_)
    perm = permutation_importance(
        model, X_test_t, y_test, n_repeats=10, random_state=42,
        scoring="roc_auc", n_jobs=1
    )
    perm_mean = aggregate_transformed_importance(names, perm.importances_mean)
    perm_std = {}
    for name, value in zip(names, perm.importances_std):
        source = name.split("__", 1)[-1]
        for category in CATEGORICAL:
            if source.startswith(category + "_"):
                source = category
                break
        perm_std[source] = perm_std.get(source, 0.0) + float(value) ** 2
    perm_report = {key: {"mean": value, "std_approx": float(np.sqrt(perm_std.get(key, 0.0)))}
                   for key, value in perm_mean.items()}
    shap_report = {"status": "not_run"}
    try:
        import shap
        sample = X_test_t[:min(shap_sample_size, X_test_t.shape[0])]
        values = shap.TreeExplainer(model).shap_values(sample)
        if isinstance(values, list):
            values = np.asarray(values[-1])
        else:
            values = np.asarray(values)
            if values.ndim == 3:
                if values.shape[0] == sample.shape[0]:
                    values = values[:, :, 1]
                else:
                    raise ValueError(f"Unexpected SHAP dimensions: {values.shape}")
        if values.ndim != 2:
            raise ValueError(f"Unexpected SHAP dimensions: {values.shape}")
        shap_importance = aggregate_transformed_importance(names, np.abs(values).mean(axis=0))
        shap_report = {"status": "success", "sample_size": int(sample.shape[0]),
                       "mean_abs_shap_by_feature": shap_importance}
    except Exception as exc:
        shap_report = {"status": "failed", "reason": f"{type(exc).__name__}: {exc}"}
    result = {
        "project": "European Bank Customer Retention Analytics", "phase": "15.7",
        "dataset_rows": int(len(data)), "train_rows": int(len(X_train)), "test_rows": int(len(X_test)),
        "split": {"test_size": 0.2, "random_state": 42, "stratified": True},
        "model": {"type": "RandomForestClassifier", "n_estimators": 200, "min_samples_leaf": 2,
                  "class_weight": "balanced_subsample", "random_state": 42, "n_jobs": 1},
        "test_roc_auc": float(roc_auc_score(y_test, model.predict_proba(X_test_t)[:, 1])),
        "native_feature_importance": native, "permutation_importance_roc_auc": perm_report,
        "shap": shap_report,
        "privacy_note": "Aggregate feature-level importance only; no customer identifiers or row-level explanations are included."
    }
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="reports/generated/model_explainability_results.json")
    args = parser.parse_args()
    print(json.dumps(run_explainability(args.input, args.output), indent=2))
