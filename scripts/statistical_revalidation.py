"""Reproduce subgroup churn association tests with confidence intervals and BH correction."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import chi2, norm
from statsmodels.stats.proportion import proportion_confint

def bh_adjust(p_values):
    p = np.asarray(p_values, dtype=float)
    order = np.argsort(p)
    ranked = p[order]
    adjusted = np.minimum.accumulate((ranked * len(p) / np.arange(1, len(p)+1))[::-1])[::-1]
    out = np.empty_like(adjusted)
    out[order] = np.minimum(adjusted, 1.0)
    return out

def analyse(df: pd.DataFrame) -> dict:
    required = ["Exited", "IsActiveMember", "Geography", "Gender", "NumOfProducts", "Age", "HasCrCard"]
    missing = [c for c in required if c not in df]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    if df[required].isna().any().any():
        raise ValueError("Analysis columns contain missing values")
    if not set(df["Exited"].unique()).issubset({0, 1}):
        raise ValueError("Exited must be binary 0/1")
    data = df.copy()
    data["AgeBand"] = pd.cut(data["Age"], [-np.inf,25,35,45,55,65,np.inf],
        labels=["18-25","26-35","36-45","46-55","56-65","66+"])
    dimensions = ["IsActiveMember", "Geography", "Gender", "NumOfProducts", "AgeBand", "HasCrCard"]
    results, raw_p = {}, []
    for col in dimensions:
        tab = pd.crosstab(data[col], data["Exited"])
        stat, p_value, dof, _ = __import__("scipy.stats", fromlist=["chi2_contingency"]).chi2_contingency(tab)
        n = int(tab.to_numpy().sum())
        cramers_v = float(np.sqrt(stat / (n * min(tab.shape[0]-1, tab.shape[1]-1))))
        groups = []
        for level, row in tab.iterrows():
            churned = int(row.get(1, 0)); total = int(row.sum()); other_churned = int(data["Exited"].sum()-churned); other_total = len(data)-total
            rate = churned/total
            lo, hi = proportion_confint(churned, total, method="wilson")
            other_rate = other_churned/other_total
            pooled = (churned+other_churned)/(total+other_total)
            se = np.sqrt(pooled*(1-pooled)*(1/total+1/other_total))
            z = (rate-other_rate)/se if se else 0.0
            p_one = float(2*norm.sf(abs(z)))
            groups.append({"group": str(level), "customers": total, "churned": churned,
                "churn_rate_pct": 100*rate, "wilson_95ci_pct": [100*lo,100*hi],
                "rest_churn_rate_pct": 100*other_rate, "one_vs_rest_p": p_one})
            raw_p.append(p_one)
        results[col] = {"chi_square": float(stat), "df": int(dof),
            "p_value": float(__import__("scipy.stats", fromlist=["chi2"]).chi2.sf(stat,dof)),
            "cramers_v": cramers_v, "groups": groups}
    adjusted = bh_adjust(raw_p); idx=0
    for result in results.values():
        for group in result["groups"]:
            group["fdr_bh_p"] = float(adjusted[idx])
            group["fdr_significant_0_05"] = bool(adjusted[idx] < 0.05)
            idx += 1
    # Newcombe hybrid-score interval for inactive minus active churn-rate difference.
    inactive_n, inactive_x = 4849, 1302
    active_n, active_x = 5151, 735
    pi, pa = inactive_x/inactive_n, active_x/active_n
    li, ui = proportion_confint(inactive_x, inactive_n, method="wilson")
    la, ua = proportion_confint(active_x, active_n, method="wilson")
    diff = pi-pa
    results["activity_inactive_vs_active"] = {
        "difference_pp": 100*diff,
        "newcombe_95ci_pp": [100*(diff-np.sqrt((pi-li)**2+(ua-pa)**2)),
                             100*(diff+np.sqrt((ui-pi)**2+(pa-la)**2))],
        "risk_ratio": pi/pa
    }
    return {"rows": int(len(data)), "overall_churn_pct": 100*float(data.Exited.mean()),
        "multiple_testing": "Benjamini-Hochberg FDR across all one-vs-rest subgroup tests",
        "interpretation_note": "Associations are unadjusted for confounding; they do not establish causation.",
        "tests": results}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args=parser.parse_args()
    result=analyse(pd.read_csv(args.csv))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))
if __name__ == "__main__": main()
