"""Reconstruct five European Bank derived features; export aggregate-only evidence."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import pandas as pd

SOURCE_COLUMNS = ["Balance", "EstimatedSalary", "CreditScore", "IsActiveMember", "NumOfProducts", "Tenure"]

def build_features(source: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in SOURCE_COLUMNS if c not in source.columns]
    if missing:
        raise ValueError(f"Missing source columns: {missing}")
    if source[SOURCE_COLUMNS].isna().any().any():
        raise ValueError("Source columns used for feature engineering contain missing values")
    out = source.copy()
    out["FinancialValueScore"] = (
        0.50 * out["Balance"].rank(pct=True, method="average")
        + 0.30 * out["EstimatedSalary"].rank(pct=True, method="average")
        + 0.20 * out["CreditScore"].rank(pct=True, method="average")
    )
    out["CustomerValueSegment"] = pd.qcut(
        out["FinancialValueScore"], q=4,
        labels=["Low", "Moderate", "High", "Premium"], duplicates="raise",
    )
    out["RSI"] = 60 * out["IsActiveMember"] + 10 * out["NumOfProducts"]
    out["EngagementScore"] = (
        50 * out["IsActiveMember"]
        + 10 * out["NumOfProducts"].clip(upper=3)
        + 2 * out["Tenure"]
    )
    return out

def aggregate_report(source: pd.DataFrame) -> dict:
    f = build_features(source)
    segment_counts = f["CustomerValueSegment"].value_counts().reindex(
        ["Low", "Moderate", "High", "Premium"], fill_value=0
    )
    rsi_counts = f["RSI"].value_counts().sort_index()
    return {
        "source_rows": int(len(f)),
        "derived_columns": ["FinancialValueScore", "CustomerValueSegment", "RSI", "RSI_Segment", "EngagementScore"],
        "reconstruction_method": {
            "FinancialValueScore": "0.50*average-percentile-rank(Balance) + 0.30*average-percentile-rank(EstimatedSalary) + 0.20*average-percentile-rank(CreditScore)",
            "CustomerValueSegment": "pd.qcut(FinancialValueScore, 4); reconstructed equal-frequency quartiles",
            "RSI": "60*IsActiveMember + 10*NumOfProducts",
            "RSI_Segment": "Not reconstructed: historical cut-points unavailable",
            "EngagementScore": "50*IsActiveMember + 10*min(NumOfProducts, 3) + 2*Tenure",
        },
        "checks": {
            "five_expected_derived_columns_documented": True,
            "financial_score_within_0_1": bool(f["FinancialValueScore"].between(0, 1).all()),
            "customer_value_segments_all_present": bool((segment_counts > 0).all()),
            "rsi_matches_formula": bool((f["RSI"] == 60*f["IsActiveMember"] + 10*f["NumOfProducts"]).all()),
            "engagement_matches_formula": bool((f["EngagementScore"] == 50*f["IsActiveMember"] + 10*f["NumOfProducts"].clip(upper=3) + 2*f["Tenure"]).all()),
            "rsi_segment_thresholds_verified": False,
            "historical_master_row_level_match_verified": False,
        },
        "customer_value_segment_counts": {str(k): int(v) for k, v in segment_counts.items()},
        "financial_value_score": {"min": round(float(f["FinancialValueScore"].min()), 6), "max": round(float(f["FinancialValueScore"].max()), 6), "mean": round(float(f["FinancialValueScore"].mean()), 6)},
        "rsi": {"min": int(f["RSI"].min()), "max": int(f["RSI"].max()), "mean": round(float(f["RSI"].mean()), 4), "value_counts": {str(int(k)): int(v) for k, v in rsi_counts.items()}},
        "engagement_score": {"min": int(f["EngagementScore"].min()), "max": int(f["EngagementScore"].max()), "mean": round(float(f["EngagementScore"].mean()), 4)},
        "status": "PARTIAL: formula reconstruction performed; historical RSI segment thresholds and original master file comparison remain unverified",
    }

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = aggregate_report(pd.read_csv(args.csv))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
