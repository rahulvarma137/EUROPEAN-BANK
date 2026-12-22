"""Reproduce churn association tests, confidence intervals and BH correction."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2, chi2_contingency, norm
from statsmodels.stats.proportion import proportion_confint


def bh_adjust(p_values):
    """Benjamini-Hochberg adjusted p-values in the original input order."""
    p = np.asarray(p_values, dtype=float)
    if p.size == 0:
        return np.asarray([], dtype=float)
    if not np.isfinite(p).all() or ((p < 0) | (p > 1)).any():
        raise ValueError("p-values must be finite and between 0 and 1")
    order = np.argsort(p)
    ranked = p[order]
    adjusted = np.minimum.accumulate(
        (ranked * len(p) / np.arange(1, len(p) + 1))[::-1]
    )[::-1]
    out = np.empty_like(adjusted)
    out[order] = np.minimum(adjusted, 1.0)
    return out


def newcombe_difference_ci(x1: int, n1: int, x2: int, n2: int, alpha: float = 0.05):
    """Newcombe hybrid-score CI for the difference of two independent proportions."""
    if min(n1, n2) <= 0:
        raise ValueError("Both groups must contain at least one observation")
    p1, p2 = x1 / n1, x2 / n2
    l1, u1 = proportion_confint(x1, n1, alpha=alpha, method="wilson")
    l2, u2 = proportion_confint(x2, n2, alpha=alpha, method="wilson")
    difference = p1 - p2
    lower = difference - np.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    upper = difference + np.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return [float(100 * lower), float(100 * upper)]


def analyse(df: pd.DataFrame) -> dict:
    required = [
        "Exited", "IsActiveMember", "Geography", "Gender",
        "NumOfProducts", "Age", "HasCrCard",
    ]
    missing = [c for c in required if c not in df]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    if df[required].isna().any().any():
        raise ValueError("Analysis columns contain missing values")
    if not set(df["Exited"].unique()).issubset({0, 1}):
        raise ValueError("Exited must be binary 0/1")
    if len(df) < 2:
        raise ValueError("At least two observations are required")

    data = df.copy()
    data["AgeBand"] = pd.cut(
        data["Age"], [-np.inf, 25, 35, 45, 55, 65, np.inf],
        labels=["18-25", "26-35", "36-45", "46-55", "56-65", "66+"],
    )
    if data["AgeBand"].isna().any():
        raise ValueError("Age contains values that could not be assigned to an age band")

    dimensions = [
        "IsActiveMember", "Geography", "Gender",
        "NumOfProducts", "AgeBand", "HasCrCard",
    ]
    results, raw_p = {}, []
    for col in dimensions:
        tab = pd.crosstab(data[col], data["Exited"])
        if tab.shape[0] < 2 or tab.shape[1] < 2:
            raise ValueError(f"{col} must contain at least two groups and both outcome classes")
        stat, p_value, dof, _ = chi2_contingency(tab)
        n = int(tab.to_numpy().sum())
        cramers_v = float(np.sqrt(stat / (n * min(tab.shape[0] - 1, tab.shape[1] - 1))))
        groups = []
        for level, row in tab.iterrows():
            churned = int(row.get(1, 0))
            total = int(row.sum())
            other_churned = int(data["Exited"].sum() - churned)
            other_total = len(data) - total
            rate = churned / total
            lo, hi = proportion_confint(churned, total, method="wilson")
            other_rate = other_churned / other_total
            pooled = (churned + other_churned) / (total + other_total)
            se = np.sqrt(pooled * (1 - pooled) * (1 / total + 1 / other_total))
            z = (rate - other_rate) / se if se else 0.0
            p_one = float(2 * norm.sf(abs(z)))
            groups.append({
                "group": str(level),
                "customers": total,
                "churned": churned,
                "churn_rate_pct": float(100 * rate),
                "wilson_95ci_pct": [float(100 * lo), float(100 * hi)],
                "rest_churn_rate_pct": float(100 * other_rate),
                "difference_vs_rest_pp": float(100 * (rate - other_rate)),
                "newcombe_95ci_vs_rest_pp": newcombe_difference_ci(
                    churned, total, other_churned, other_total
                ),
                "one_vs_rest_p": p_one,
            })
            raw_p.append(p_one)
        results[col] = {
            "chi_square": float(stat),
            "df": int(dof),
            "p_value": float(chi2.sf(stat, dof)),
            "cramers_v": cramers_v,
            "groups": groups,
        }

    adjusted = bh_adjust(raw_p)
    idx = 0
    for result in results.values():
        for group in result["groups"]:
            group["fdr_bh_p"] = float(adjusted[idx])
            group["fdr_significant_0_05"] = bool(adjusted[idx] < 0.05)
            idx += 1

    # Derive the activity comparison from the supplied data; never hard-code cohort counts.
    activity = data.groupby("IsActiveMember", observed=True)["Exited"].agg(["count", "sum"])
    if not {0, 1}.issubset(set(activity.index)):
        raise ValueError("Both active and inactive cohorts are required")
    inactive_n, inactive_x = int(activity.loc[0, "count"]), int(activity.loc[0, "sum"])
    active_n, active_x = int(activity.loc[1, "count"]), int(activity.loc[1, "sum"])
    inactive_rate, active_rate = inactive_x / inactive_n, active_x / active_n
    results["activity_inactive_vs_active"] = {
        "difference_pp": float(100 * (inactive_rate - active_rate)),
        "newcombe_95ci_pp": newcombe_difference_ci(
            inactive_x, inactive_n, active_x, active_n
        ),
        "risk_ratio": float(inactive_rate / active_rate) if active_rate else None,
        "inactive_customers": inactive_n,
        "active_customers": active_n,
    }
    return {
        "rows": int(len(data)),
        "overall_churn_pct": 100 * float(data.Exited.mean()),
        "multiple_testing": "Benjamini-Hochberg FDR across all one-vs-rest subgroup tests",
        "interpretation_note": (
            "Associations are unadjusted for confounding; confidence intervals quantify "
            "sampling uncertainty and do not establish causation."
        ),
        "tests": results,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = analyse(pd.read_csv(args.csv))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
