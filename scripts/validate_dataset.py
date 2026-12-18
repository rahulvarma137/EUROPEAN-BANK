"""Privacy-conscious structural validation and aggregate KPI export for European Bank."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = [
    "Year", "CustomerId", "Surname", "CreditScore", "Geography", "Gender",
    "Age", "Tenure", "Balance", "NumOfProducts", "HasCrCard",
    "IsActiveMember", "EstimatedSalary", "Exited",
]
BINARY_COLUMNS = ["HasCrCard", "IsActiveMember", "Exited"]

def validate_dataset(path: str | Path) -> dict:
    df = pd.read_csv(path)
    missing_columns = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")
    if len(df.columns) != len(REQUIRED_COLUMNS):
        raise ValueError(f"Expected {len(REQUIRED_COLUMNS)} columns; found {len(df.columns)}")

    checks = {
        "row_count": len(df) == 10_000,
        "column_count": len(df.columns) == 14,
        "missing_cells_zero": int(df.isna().sum().sum()) == 0,
        "duplicate_rows_zero": int(df.duplicated().sum()) == 0,
        "duplicate_customer_ids_zero": int(df["CustomerId"].duplicated().sum()) == 0,
        "year_is_2025": set(df["Year"].dropna().unique()) == {2025},
        "binary_fields_valid": all(set(df[c].dropna().unique()).issubset({0, 1}) for c in BINARY_COLUMNS),
        "original_columns_exact": list(df.columns) == REQUIRED_COLUMNS,
    }
    if not checks["binary_fields_valid"]:
        raise ValueError("One or more binary fields contain values outside 0/1")

    def cohort(column: str) -> dict:
        grouped = df.groupby(column, dropna=False, observed=True)["Exited"].agg(
            customers="size", exits="sum", churn_rate="mean"
        )
        return {
            str(k): {
                "customers": int(v.customers),
                "exits": int(v.exits),
                "churn_rate_pct": round(float(v.churn_rate) * 100, 4),
            }
            for k, v in grouped.iterrows()
        }

    active = df.groupby("IsActiveMember")["Exited"].mean()
    q75 = float(df["Balance"].quantile(.75))
    high_balance = df[df["Balance"] >= q75]
    high_balance_inactive = high_balance[high_balance["IsActiveMember"] == 0]
    result = {
        "dataset": {
            "rows": int(len(df)),
            "columns": int(len(df.columns)),
            "year_values": sorted(int(x) for x in df["Year"].dropna().unique()),
        },
        "checks": checks,
        "quality_counts": {
            "missing_cells": int(df.isna().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum()),
            "duplicate_customer_ids": int(df["CustomerId"].duplicated().sum()),
        },
        "overall": {
            "customers": int(len(df)),
            "exits": int(df["Exited"].sum()),
            "retained": int((df["Exited"] == 0).sum()),
            "churn_rate_pct": round(float(df["Exited"].mean()) * 100, 4),
        },
        "cohorts": {
            "activity": cohort("IsActiveMember"),
            "geography": cohort("Geography"),
            "gender": cohort("Gender"),
            "products": cohort("NumOfProducts"),
        },
        "age_groups": {},
        "card_ownership": cohort("HasCrCard"),
        "high_balance": {
            "q75_threshold": round(q75, 2),
            "customers": int(len(high_balance)),
            "inactive_customers": int(len(high_balance_inactive)),
            "inactive_share_pct": round(float((high_balance["IsActiveMember"] == 0).mean()) * 100, 4),
            "inactive_exits": int(high_balance_inactive["Exited"].sum()),
            "inactive_churn_pct": round(float(high_balance_inactive["Exited"].mean()) * 100, 4),
        },
        "additional_metrics": {
            "average_products": round(float(df["NumOfProducts"].mean()), 4),
            "median_balance": round(float(df["Balance"].median()), 2),
            "median_estimated_salary": round(float(df["EstimatedSalary"].median()), 2),
            "inactive_to_active_churn_ratio": round(float(active.loc[0] / active.loc[1]), 4),
        },
    }
    bins = [0, 25, 35, 45, 55, 65, float("inf")]
    labels = ["18-25", "26-35", "36-45", "46-55", "56-65", "66+"]
    df["AgeGroup"] = pd.cut(df["Age"], bins=bins, labels=labels, include_lowest=True)
    result["age_groups"] = cohort("AgeGroup")
    result["all_checks_pass"] = all(checks.values())
    return result

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="Path to approved source CSV; do not commit customer-level data")
    parser.add_argument("--output", type=Path, help="Optional path for aggregate JSON output")
    args = parser.parse_args()
    report = validate_dataset(args.csv)
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    if not report["all_checks_pass"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
