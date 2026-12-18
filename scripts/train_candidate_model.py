"""Reproducible Phase 15.10.3 Random Forest training and evaluation.

Usage:
  python scripts/train_candidate_model.py path/to/European_Bank.csv \
    --output reports/generated/phase_15_10_3_training_results.json \
    --artifact /private/path/european_bank_rf400_pipeline.joblib

The fitted pipeline is written only to the explicitly supplied artifact path.
Never point --artifact at a public repository path.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score, average_precision_score, brier_score_loss,
    confusion_matrix, f1_score, precision_recall_curve,
    precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

NUMERIC = [
    "CreditScore", "Age", "Tenure", "Balance", "NumOfProducts",
    "HasCrCard", "IsActiveMember", "EstimatedSalary",
]
CATEGORICAL = ["Geography", "Gender"]
FEATURES = NUMERIC + CATEGORICAL
TARGET = "Exited"
REQUIRED = ["Year", "CustomerId", "Surname"] + FEATURES + [TARGET]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_source(frame: pd.DataFrame) -> dict:
    missing_columns = [column for column in REQUIRED if column not in frame.columns]
    if missing_columns:
        raise ValueError(f"Missing required source columns: {missing_columns}")
    if frame[REQUIRED].isna().any().any():
        raise ValueError("Required source fields contain missing values.")
    if frame["CustomerId"].duplicated().any():
        raise ValueError("CustomerId values must be unique.")
    if frame.duplicated().any():
        raise ValueError("Duplicate source rows are not permitted.")
    if not set(frame[TARGET].unique()).issubset({0, 1}):
        raise ValueError("Exited must contain only binary 0/1 values.")
    if not set(frame["Year"].unique()).issubset({2025}):
        raise ValueError("Unexpected Year value; expected 2025.")
    for column in ["HasCrCard", "IsActiveMember"]:
        if not set(frame[column].unique()).issubset({0, 1}):
            raise ValueError(f"{column} must contain only binary 0/1 values.")
    return {
        "rows": int(len(frame)),
        "columns": int(len(frame.columns)),
        "year_values": sorted(int(value) for value in frame["Year"].unique()),
        "missing_cells": int(frame.isna().sum().sum()),
        "duplicate_rows": int(frame.duplicated().sum()),
        "duplicate_customer_ids": int(frame["CustomerId"].duplicated().sum()),
    }


def make_pipeline() -> Pipeline:
    numeric = SimpleImputer(strategy="median")
    categorical = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    preprocess = ColumnTransformer([
        ("numeric", numeric, NUMERIC),
        ("categorical", categorical, CATEGORICAL),
    ])
    estimator = RandomForestClassifier(
        n_estimators=400,
        min_samples_leaf=2,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=-1,
    )
    return Pipeline([("preprocess", preprocess), ("model", estimator)])


def metrics(y_true, probabilities, threshold: float) -> dict:
    prediction = (np.asarray(probabilities) >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, prediction, labels=[0, 1]).ravel()
    return {
        "threshold": float(threshold),
        "accuracy": float(accuracy_score(y_true, prediction)),
        "precision_churn": float(precision_score(y_true, prediction, zero_division=0)),
        "recall_churn": float(recall_score(y_true, prediction, zero_division=0)),
        "f1_churn": float(f1_score(y_true, prediction, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, probabilities)),
        "average_precision": float(average_precision_score(y_true, probabilities)),
        "brier_score": float(brier_score_loss(y_true, probabilities)),
        "confusion_matrix": {
            "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)
        },
    }


def train(source: Path, output: Path, artifact: Path) -> dict:
    frame = pd.read_csv(source)
    data_quality = validate_source(frame)
    X = frame[FEATURES].copy()
    y = frame[TARGET].astype(int)

    # Fixed stratified 60/20/20 split: test is isolated before validation selection.
    X_train_validation, X_test, y_train_validation, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    X_train, X_validation, y_train, y_validation = train_test_split(
        X_train_validation, y_train_validation,
        test_size=0.25, random_state=43, stratify=y_train_validation
    )

    pipeline = make_pipeline()
    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    cv_scores = cross_val_score(
        pipeline, X_train, y_train, cv=cv, scoring="roc_auc", n_jobs=1
    )
    pipeline.fit(X_train, y_train)

    validation_probability = pipeline.predict_proba(X_validation)[:, 1]
    precision, recall, thresholds = precision_recall_curve(
        y_validation, validation_probability
    )
    f1_values = (
        2 * precision[:-1] * recall[:-1]
        / np.maximum(precision[:-1] + recall[:-1], 1e-12)
    )
    selected_threshold = float(thresholds[int(np.nanargmax(f1_values))])

    # The final test partition is evaluated once, after threshold selection.
    test_probability = pipeline.predict_proba(X_test)[:, 1]
    validation_metrics = metrics(
        y_validation, validation_probability, selected_threshold
    )
    test_selected = metrics(y_test, test_probability, selected_threshold)
    test_default = metrics(y_test, test_probability, 0.50)

    artifact.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, artifact, compress=3)
    result = {
        "phase": "15.10.3",
        "status": "trained_and_tested_locally_not_production_approved",
        "dataset": {**data_quality, "sha256": sha256_file(source)},
        "target": {
            "name": TARGET, "churn_rate": float(y.mean()),
            "positive_rows": int(y.sum()),
        },
        "features": FEATURES,
        "excluded_columns": ["CustomerId", "Surname", "Year"],
        "configuration": {
            "estimator": "RandomForestClassifier",
            "n_estimators": 400, "min_samples_leaf": 2,
            "class_weight": "balanced_subsample", "random_state": 42,
            "n_jobs": -1, "numeric_imputation": "median",
            "categorical_imputation": "most_frequent",
            "categorical_encoding": "OneHotEncoder(handle_unknown=ignore)",
        },
        "split": {
            "strategy": "stratified 60/20/20 train/validation/test",
            "train_rows": int(len(X_train)),
            "validation_rows": int(len(X_validation)),
            "test_rows": int(len(X_test)),
            "train_random_state": 42,
            "validation_random_state": 43,
            "holdout_random_state": 42,
        },
        "cross_validation": {
            "method": "3-fold stratified ROC-AUC on training partition only",
            "fold_scores": [float(value) for value in cv_scores],
            "mean": float(cv_scores.mean()),
            "std": float(cv_scores.std(ddof=1)),
        },
        "threshold_selection": {
            "method": "maximum F1 on validation partition only",
            "selected_threshold": selected_threshold,
            "validation_metrics": validation_metrics,
        },
        "final_test": {
            "metrics_at_validation_selected_threshold": test_selected,
            "metrics_at_default_threshold_0_50": test_default,
        },
        "runtime": {
            "python": platform.python_version(),
            "package_versions": {
                name: importlib.metadata.version(name)
                for name in ["pandas", "numpy", "scikit-learn", "joblib"]
            },
        },
        "artifact": {
            "filename": artifact.name,
            "sha256": sha256_file(artifact),
            "storage": "caller-specified private path; do not commit model binary",
        },
        "limitations": [
            "Single supplied retrospective dataset; not evidence of prospective performance.",
            "Validation F1 threshold is selected on validation data; test partition used once for final evaluation.",
            "No external temporal validation or independent institution dataset.",
            "Not approved for automated customer decisions or production deployment.",
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--artifact", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(train(args.csv, args.output, args.artifact), indent=2))


if __name__ == "__main__":
    main()
