"""Client-uploaded multi-period customer retention analysis across reporting years."""
from __future__ import annotations

import pandas as pd


def analyse_uploaded_periods(
    data: pd.DataFrame,
    customer_id: str,
    reporting_period: str,
    exited: str | None = None,
    start_year: int = 1900,
    end_year: int = 2200,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Validate customer-period snapshots and return aggregate period/transition outputs.

    Absence from the next snapshot is reported as "not observed again", not churn.
    Churn rates are calculated only when an explicit binary exit/status field is mapped.
    No customer-level rows or identifiers are returned.
    """
    if start_year > end_year:
        raise ValueError("start_year must be less than or equal to end_year")
    mapped = [customer_id, reporting_period] + ([exited] if exited else [])
    if len(set(mapped)) != len(mapped):
        raise ValueError("Customer key, reporting period and exit status must map to different columns")
    required = [customer_id, reporting_period]
    if exited:
        required.append(exited)
    missing = [col for col in required if col not in data.columns]
    if missing:
        raise ValueError("Missing mapped columns: " + ", ".join(missing))

    frame = data[required].copy()
    frame = frame.rename(columns={customer_id: "CustomerKey", reporting_period: "ReportingPeriod"})
    if exited:
        frame = frame.rename(columns={exited: "Exited"})
    if frame[["CustomerKey", "ReportingPeriod"]].isna().any().any():
        raise ValueError("Customer ID and reporting period cannot contain blank values.")
    if exited and frame["Exited"].isna().any():
        raise ValueError("Exit/status field contains blank values; clean or remap it first.")

    frame["CustomerKey"] = frame["CustomerKey"].astype(str).str.strip()
    if frame["CustomerKey"].eq("").any():
        raise ValueError("Customer ID contains blank values.")
    raw_period = frame["ReportingPeriod"]
    # A plain numeric year (e.g. 2024) means the annual period ending in that year,
    # not a Unix-nanosecond timestamp.
    numeric_period = pd.to_numeric(raw_period, errors="coerce")
    is_year_only = (
        numeric_period.notna().all()
        and numeric_period.between(start_year, end_year).all()
        and numeric_period.mod(1).eq(0).all()
    )
    if is_year_only:
        frame["_period"] = pd.to_datetime(
            numeric_period.astype(int).astype(str) + "-12-31", errors="coerce"
        )
    else:
        frame["_period"] = pd.to_datetime(raw_period, format="mixed", errors="coerce")
    if frame["_period"].isna().any():
        raise ValueError("Some reporting-period values could not be read as dates.")
    frame["Year"] = frame["_period"].dt.year
    frame = frame.loc[frame["Year"].between(start_year, end_year)].copy()
    if frame.empty:
        raise ValueError(f"No records found between {start_year} and {end_year}.")
    if frame.duplicated(["CustomerKey", "_period"]).any():
        raise ValueError("Duplicate customer records exist for the same reporting period.")

    if exited:
        numeric = pd.to_numeric(frame["Exited"], errors="coerce")
        if numeric.isna().any() or not set(numeric.unique()).issubset({0, 1}):
            raise ValueError("Exit/status must be numeric 0/1 (0=retained, 1=exited).")
        frame["Exited"] = numeric.astype(int)

    period_rows = []
    customer_sets = []
    for period, cohort in frame.groupby("_period", sort=True):
        count = int(cohort["CustomerKey"].nunique())
        row = {
            "Reporting period": period.date().isoformat(),
            "Year": int(period.year),
            "Customers observed": count,
        }
        if exited:
            exits = int(cohort["Exited"].sum())
            row.update({
                "Observed exits": exits,
                "Observed churn (%)": round(exits / count * 100, 4) if count else None,
                "Observed retention (%)": round((count - exits) / count * 100, 4) if count else None,
            })
        period_rows.append(row)
        customer_sets.append((period, set(cohort["CustomerKey"])))

    if len(customer_sets) < 2:
        raise ValueError("At least two distinct reporting periods are required for trend analysis.")

    transition_rows = []
    for (from_period, previous), (to_period, current) in zip(customer_sets, customer_sets[1:]):
        continuing = len(previous & current)
        transition_rows.append({
            "From period": from_period.date().isoformat(),
            "To period": to_period.date().isoformat(),
            "Prior-period customers": len(previous),
            "Customers observed again": continuing,
            "Not observed in next period": len(previous - current),
            "Repeat-customer retention (%)": round(continuing / len(previous) * 100, 4) if previous else None,
        })

    periods = pd.DataFrame(period_rows)
    transitions = pd.DataFrame(transition_rows)
    summary = {
        "input_rows": int(len(data)),
        "analysed_rows": int(len(frame)),
        "unique_customers": int(frame["CustomerKey"].nunique()),
        "reporting_periods": int(frame["_period"].nunique()),
        "first_period": periods.iloc[0]["Reporting period"],
        "last_period": periods.iloc[-1]["Reporting period"],
        "years": sorted(frame["Year"].unique().astype(int).tolist()),
        "explicit_exit_status_available": bool(exited),
        "excluded_out_of_range_rows": int(len(data) - len(frame)),
    }
    return periods, transitions, summary



def build_annual_period_summary(periods: pd.DataFrame) -> pd.DataFrame:
    """Aggregate period churn with customer-count weighting, not an unweighted mean."""
    required = {"Year", "Customers observed", "Observed exits"}
    missing = sorted(required - set(periods.columns))
    if missing:
        raise ValueError("Annual churn summary requires columns: " + ", ".join(missing))
    frame = periods.copy()
    frame["Customers observed"] = pd.to_numeric(frame["Customers observed"], errors="coerce")
    frame["Observed exits"] = pd.to_numeric(frame["Observed exits"], errors="coerce")
    if frame[["Year", "Customers observed", "Observed exits"]].isna().any().any():
        raise ValueError("Annual summary fields must not contain missing or non-numeric values")
    if (frame["Customers observed"] <= 0).any():
        raise ValueError("Each reporting period must contain at least one customer")
    if ((frame["Observed exits"] < 0) | (frame["Observed exits"] > frame["Customers observed"])).any():
        raise ValueError("Observed exits must be between zero and customers observed")
    annual = frame.groupby("Year", as_index=False).agg(
        **{
            "Customer-period observations": ("Customers observed", "sum"),
            "Observed exits": ("Observed exits", "sum"),
            "Reporting periods": ("Year", "size"),
        }
    )
    annual["Weighted period churn (%)"] = (annual["Observed exits"] / annual["Customer-period observations"] * 100).round(4)
    annual["Weighted period retention (%)"] = (100 - annual["Weighted period churn (%)"]).round(4)
    return annual
