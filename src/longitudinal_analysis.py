"""Longitudinal retention helpers for future multi-period customer snapshots.

Input customer identifiers must be stable pseudonymous keys. This module returns
aggregate period and transition summaries only; it never returns customer rows.
"""
from __future__ import annotations

import pandas as pd


def build_longitudinal_summary(
    data: pd.DataFrame,
    customer_id: str = "CustomerId",
    period: str = "ReportingPeriod",
    exited: str = "Exited",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build period churn and adjacent-period customer-retention summaries.

    Requires at least two dated reporting periods and one row per customer-period.
    Exited is interpreted as the observed exit indicator for that period.
    """
    required = [customer_id, period, exited]
    missing = [column for column in required if column not in data.columns]
    if missing:
        raise ValueError(f"Missing longitudinal fields: {missing}")
    frame = data[required].copy()
    if frame.isna().any().any():
        raise ValueError("Longitudinal fields contain missing values")
    if not set(frame[exited].unique()).issubset({0, 1}):
        raise ValueError("Exited must contain only binary 0/1 values")
    frame["_period_order"] = pd.to_datetime(frame[period], format="mixed", errors="coerce")
    if frame["_period_order"].isna().any():
        raise ValueError("ReportingPeriod must contain parseable dates or timestamps")
    if frame.duplicated([customer_id, "_period_order"]).any():
        raise ValueError("Each customer must have at most one row per reporting period")
    periods = (
        frame[["_period_order"]]
        .drop_duplicates()
        .sort_values("_period_order")
        .reset_index(drop=True)
    )
    if len(periods) < 2:
        raise ValueError("At least two distinct reporting periods are required")

    period_rows = []
    customer_sets = []
    for value in periods["_period_order"]:
        cohort = frame.loc[frame["_period_order"].eq(value)]
        total = len(cohort)
        exits = int(cohort[exited].sum())
        period_rows.append({
            "Reporting period": value.date().isoformat(),
            "Customers observed": total,
            "Observed exits": exits,
            "Observed churn (%)": round(exits / total * 100, 4),
            "Observed retention (%)": round((total - exits) / total * 100, 4),
        })
        customer_sets.append(set(cohort[customer_id]))

    transition_rows = []
    for index in range(len(periods) - 1):
        previous = customer_sets[index]
        current = customer_sets[index + 1]
        continuing = len(previous & current)
        transition_rows.append({
            "From period": periods.loc[index, "_period_order"].date().isoformat(),
            "To period": periods.loc[index + 1, "_period_order"].date().isoformat(),
            "Prior-period customers": len(previous),
            "Customers observed again": continuing,
            "Not observed in next period": len(previous - current),
            "Repeat-customer retention (%)": round(
                continuing / len(previous) * 100, 4
            ) if previous else float("nan"),
        })

    return pd.DataFrame(period_rows), pd.DataFrame(transition_rows)
