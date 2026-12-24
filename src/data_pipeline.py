"""Validated source-data preparation for the European Bank dashboard."""
from __future__ import annotations

import numpy as np
import pandas as pd

REQUIRED = [
    "Year", "CreditScore", "Geography", "Gender", "Age", "Tenure",
    "Balance", "NumOfProducts", "HasCrCard", "IsActiveMember",
    "EstimatedSalary", "Exited",
]
FINANCIAL_VALUE_WEIGHTS = {
    "Balance": 0.50,
    "EstimatedSalary": 0.30,
    "CreditScore": 0.20,
}

NUMERIC = [
    "CreditScore", "Age", "Tenure", "Balance", "NumOfProducts",
    "HasCrCard", "IsActiveMember", "EstimatedSalary", "Exited",
]


def prepare(source: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """Validate a 12-column de-identified customer cohort and derive documented features."""
    missing = [column for column in REQUIRED if column not in source.columns]
    if missing:
        raise ValueError("Required source columns are missing: " + ", ".join(missing))
    if len(source.columns) != 12:
        raise ValueError(
            f"Expected exactly 12 de-identified source columns; received {len(source.columns)}."
        )

    df = source.copy()
    if df.isna().any().any():
        raise ValueError("Source contains missing values; resolve them before analysis.")
    # Identical analytical profiles can belong to different customers after direct
    # identifiers are removed. Do not mistake duplicate feature rows for duplicate
    # people; client uploads with a customer key are checked upstream in client_data.
    years = pd.to_numeric(df["Year"], errors="coerce")
    if years.isna().any() or not years.between(1900, 2200).all():
        raise ValueError("Year must contain valid years between 1900 and 2200.")
    df["Year"] = years.astype(int)

    for column in NUMERIC:
        converted = pd.to_numeric(df[column], errors="coerce")
        if converted.isna().any() or not np.isfinite(converted.to_numpy(dtype=float)).all():
            raise ValueError(f"Column {column} contains non-numeric or non-finite values.")
        df[column] = converted

    for column in ["HasCrCard", "IsActiveMember", "Exited"]:
        if not set(df[column].unique()).issubset({0, 1}):
            raise ValueError(f"Column {column} must contain only 0/1 values.")

    df["AgeGroup"] = pd.cut(
        df["Age"], [0, 25, 35, 45, 55, 65, np.inf],
        labels=["18–25", "26–35", "36–45", "46–55", "56–65", "66+"],
        include_lowest=True,
    )
    df["ActivityStatus"] = np.where(df["IsActiveMember"].eq(1), "Active", "Inactive")
    df["ExitStatus"] = np.where(df["Exited"].eq(1), "Exited", "Retained")
    df["ProductDepth"] = np.select(
        [
            df["NumOfProducts"].eq(1),
            df["NumOfProducts"].eq(2),
            df["NumOfProducts"].ge(3),
        ],
        ["Single product", "Two products", "3+ products"],
        default="Unknown",
    )
    # Exploratory, sample-relative attribute score; not a bank profitability / CLV metric.
    df["FinancialValueScore"] = sum(
        weight * df[column].rank(pct=True, method="average")
        for column, weight in FINANCIAL_VALUE_WEIGHTS.items()
    )
    df["RSI"] = 60 * df["IsActiveMember"] + 10 * df["NumOfProducts"]
    df["EngagementScore"] = (
        50 * df["IsActiveMember"]
        + 10 * df["NumOfProducts"].clip(upper=3)
        + 2 * df["Tenure"]
    )

    segment_codes = pd.qcut(
        df["FinancialValueScore"], 4, labels=False, duplicates="drop"
    )
    segment_count = int(segment_codes.max()) + 1 if segment_codes.notna().any() else 0
    segment_names = ["Low", "Moderate", "High", "Premium"][:segment_count]
    df["CustomerValueSegment"] = segment_codes.map(
        {index: name for index, name in enumerate(segment_names)}
    )

    q75 = float(df["Balance"].quantile(0.75))
    df["HighBalance"] = df["Balance"].ge(q75)
    df["RiskFlag"] = np.select(
        [
            df["Exited"].eq(1),
            df["IsActiveMember"].eq(0) & df["HighBalance"],
            df["IsActiveMember"].eq(0),
            df["NumOfProducts"].eq(1),
        ],
        ["Exited", "High-balance inactive", "Inactive", "Single-product"],
        default="Monitor",
    )
    return df, q75
