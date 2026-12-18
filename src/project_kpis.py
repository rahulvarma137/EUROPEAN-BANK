"""Transparent operational KPI definitions for the European Bank project."""
from __future__ import annotations

import numpy as np
import pandas as pd


def calculate_project_kpis(
    df: pd.DataFrame, reference_df: pd.DataFrame | None = None
) -> dict[str, float]:
    """Calculate five documented-project KPIs using explicit operational definitions.

    Definitions:
    - Engagement Retention Ratio: active retention / inactive retention.
    - Product Depth Index: retained mean product count / exited mean product count.
    - High-Balance Disengagement Rate: inactive customers at/above the population
      balance 75th percentile / all customers at/above that threshold.
    - Credit Card Stickiness Score: card-owner retention minus non-owner retention,
      in percentage points.
    - Relationship Strength Index: population mean of 60*active + 10*product count.

    These are implementation definitions; the project brief describes KPI intent
    but does not provide complete mathematical formulae for all five.
    """
    required = {"IsActiveMember", "NumOfProducts", "Balance", "HasCrCard", "Exited"}
    missing = sorted(required.difference(df.columns))
    if missing:
        raise ValueError(f"Missing KPI columns: {', '.join(missing)}")
    if df.empty:
        raise ValueError("Cannot calculate project KPIs for an empty dataset.")
    if df[list(required)].isna().any().any():
        raise ValueError("KPI input contains missing values.")
    for col in ["IsActiveMember", "HasCrCard", "Exited"]:
        if not set(df[col].unique()).issubset({0, 1}):
            raise ValueError(f"{col} must contain only 0/1 values.")

    active = df[df["IsActiveMember"].eq(1)]
    inactive = df[df["IsActiveMember"].eq(0)]
    active_retention = 1.0 - float(active["Exited"].mean()) if len(active) else np.nan
    inactive_retention = 1.0 - float(inactive["Exited"].mean()) if len(inactive) else np.nan
    engagement_ratio = (
        active_retention / inactive_retention
        if pd.notna(active_retention) and inactive_retention != 0 else np.nan
    )

    retained = df[df["Exited"].eq(0)]
    exited = df[df["Exited"].eq(1)]
    retained_depth = float(retained["NumOfProducts"].mean()) if len(retained) else np.nan
    exited_depth = float(exited["NumOfProducts"].mean()) if len(exited) else np.nan
    product_depth_index = (
        retained_depth / exited_depth
        if pd.notna(retained_depth) and pd.notna(exited_depth) and exited_depth != 0
        else np.nan
    )

    population = reference_df if reference_df is not None else df
    if "Balance" not in population.columns:
        raise ValueError("Reference population is missing Balance column.")
    if population.empty or population["Balance"].isna().any():
        raise ValueError("Reference population Balance must be non-empty and complete.")
    threshold = float(population["Balance"].quantile(0.75))
    high_balance = df[df["Balance"].ge(threshold)]
    high_balance_inactive = high_balance[high_balance["IsActiveMember"].eq(0)]
    high_balance_disengagement = (
        len(high_balance_inactive) / len(high_balance) * 100 if len(high_balance) else np.nan
    )

    card = df[df["HasCrCard"].eq(1)]
    no_card = df[df["HasCrCard"].eq(0)]
    card_retention = 1.0 - float(card["Exited"].mean()) if len(card) else np.nan
    no_card_retention = 1.0 - float(no_card["Exited"].mean()) if len(no_card) else np.nan
    card_stickiness_pp = (
        (card_retention - no_card_retention) * 100
        if pd.notna(card_retention) and pd.notna(no_card_retention) else np.nan
    )

    rsi_mean = float((60 * df["IsActiveMember"] + 10 * df["NumOfProducts"]).mean())
    return {
        "engagement_retention_ratio": float(engagement_ratio),
        "product_depth_index": float(product_depth_index),
        "high_balance_disengagement_rate_pct": float(high_balance_disengagement),
        "credit_card_stickiness_score_pp": float(card_stickiness_pp),
        "relationship_strength_index_mean": rsi_mean,
        "high_balance_threshold": threshold,
        "high_balance_customers": int(len(high_balance)),
        "high_balance_inactive_customers": int(len(high_balance_inactive)),
    }
