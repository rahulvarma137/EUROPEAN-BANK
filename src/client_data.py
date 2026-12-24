"""Shared client-upload ingestion and reporting-period detection."""
from __future__ import annotations

from pathlib import Path
import pandas as pd

ANALYTICAL_COLUMNS = [
    "Year", "CreditScore", "Geography", "Gender", "Age", "Tenure",
    "Balance", "NumOfProducts", "HasCrCard", "IsActiveMember",
    "EstimatedSalary", "Exited",
]
PERIOD_CANDIDATES = (
    "ReportingPeriod", "Reporting Period", "SnapshotDate", "ReportDate",
    "Period", "Date", "Month",
)
OPTIONAL_ID_COLUMNS = ("CustomerId", "Customer ID", "ClientId", "Client ID", "Surname")


def read_client_upload(uploaded_file) -> pd.DataFrame:
    """Read one CSV or Excel upload without changing the original columns."""
    suffix = Path(uploaded_file.name).suffix.lower()
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)
    if suffix == ".csv":
        return pd.read_csv(uploaded_file)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(uploaded_file)
    raise ValueError("Upload a CSV, XLSX or XLS file.")


def _find_column(columns, candidates):
    lookup = {str(c).strip().lower().replace("_", "").replace(" ", ""): c for c in columns}
    for candidate in candidates:
        key = candidate.lower().replace("_", "").replace(" ", "")
        if key in lookup:
            return lookup[key]
    return None


def canonicalize_client_identifiers(source: pd.DataFrame) -> pd.DataFrame:
    """Add the canonical CustomerId field for supported client-ID header variants."""
    frame = source.copy()
    customer_id_col = _find_column(frame.columns, OPTIONAL_ID_COLUMNS[:4])
    if customer_id_col is not None and customer_id_col != "CustomerId":
        if "CustomerId" in frame.columns:
            raise ValueError("Multiple customer identifier columns were supplied; keep only one CustomerId field.")
        frame["CustomerId"] = frame[customer_id_col]
    return frame


def prepare_client_source(source: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    """Map a client file to the dashboard's 12 de-identified analytical fields.

    Extra identifier columns are ignored by the portfolio analytics layer. They may
    remain in the session-scoped raw upload for exact Customer 360 lookup.
    """
    if source is None or source.empty:
        raise ValueError("The uploaded file contains no customer records.")
    frame = source.copy()
    year_col = _find_column(frame.columns, ["Year"])
    period_col = _find_column(frame.columns, PERIOD_CANDIDATES)

    if year_col is None and period_col is None:
        raise ValueError("A Year or reporting date/month column is required.")

    if year_col is None:
        if str(period_col).strip().lower() == "month":
            raise ValueError("A Year column is required when the reporting period is supplied as Month.")
        parsed = pd.to_datetime(frame[period_col], errors="coerce")
        if parsed.isna().any():
            raise ValueError(f"Could not parse all values in {period_col}.")
        frame["Year"] = parsed.dt.year
    else:
        years = pd.to_numeric(frame[year_col], errors="coerce")
        if years.isna().any() or not years.between(1900, 2200).all():
            raise ValueError("Year must contain valid years (1900–2200).")
        if not years.eq(years.round()).all():
            raise ValueError("Year must contain whole-number reporting years.")
        frame["Year"] = years.astype(int)

    # If both a Year field and a full reporting date are supplied, they must
    # describe the same calendar year. Month-only fields are combined below.
    if year_col is not None and period_col is not None and str(period_col).strip().lower() != "month":
        period_dates = pd.to_datetime(frame[period_col], errors="coerce")
        if period_dates.notna().all() and not period_dates.dt.year.eq(frame["Year"]).all():
            raise ValueError("Year values do not match the calendar year in the reporting date column.")

    missing = [column for column in ANALYTICAL_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError("Required analytical columns are missing: " + ", ".join(missing))

    # The main Portfolio view is a single-period customer snapshot. Repeated
    # customer IDs indicate multiple period rows; route those files to Multi-Year
    # Analytics so the Portfolio does not silently count one person more than once.
    customer_id_col = _find_column(frame.columns, OPTIONAL_ID_COLUMNS[:4])
    if customer_id_col is not None:
        customer_ids = frame[customer_id_col].astype("string").str.strip()
        if customer_ids.isna().any() or customer_ids.eq("").any():
            raise ValueError(f"{customer_id_col} contains blank customer identifiers.")
        if customer_ids.duplicated().any():
            raise ValueError(
                "Repeated customer IDs were found. The Portfolio dashboard expects one row per customer for one reporting snapshot. "
                "Use the Multi-Year Analytics page for multiple customer-period records."
            )

    # Geography and Gender are required grouping dimensions. Normalize whitespace
    # and reject empty labels so blank categories cannot silently distort cohorts.
    for category in ("Geography", "Gender"):
        frame[category] = frame[category].astype("string").str.strip()
        if frame[category].isna().any() or frame[category].eq("").any():
            raise ValueError(f"{category} contains blank category values.")

    # Standardize column order and discard identifiers from aggregate analytics.
    analytical = frame[ANALYTICAL_COLUMNS].copy()
    if period_col is not None:
        raw_period = frame[period_col]
        parsed = pd.to_datetime(raw_period, errors="coerce")
        # A separate Month field is common in monthly banking exports; combine it
        # with Year and reject invalid month values instead of letting pandas
        # interpret integers as nanoseconds since the Unix epoch.
        if str(period_col).strip().lower() == "month":
            month_num = pd.to_numeric(raw_period, errors="coerce")
            if month_num.notna().all():
                if (
                    not month_num.between(1, 12).all()
                    or not month_num.eq(month_num.round()).all()
                ):
                    raise ValueError("Month must contain whole-number values from 1 to 12.")
                month_values = month_num.astype(int)
            else:
                month_dates = pd.to_datetime(
                    raw_period.astype("string").str.strip(), format="%B", errors="coerce"
                )
                if month_dates.isna().any():
                    month_dates = pd.to_datetime(
                        raw_period.astype("string").str.strip(), format="%b", errors="coerce"
                    )
                if month_dates.isna().any():
                    raise ValueError("Month must contain month numbers (1–12) or valid month names.")
                month_values = month_dates.dt.month
            parsed = pd.to_datetime(
                frame["Year"].astype(str) + "-" + month_values.astype(int).astype(str) + "-01",
                errors="coerce",
            )
        if parsed.notna().all():
            period_min, period_max = parsed.min(), parsed.max()
            if period_min.to_period("M") == period_max.to_period("M"):
                label = period_min.strftime("%B %Y")
            else:
                label = f"{period_min.strftime('%b %Y')} – {period_max.strftime('%b %Y')}"
        else:
            values = raw_period.dropna().astype(str).unique().tolist()
            label = ", ".join(values[:3]) + ("…" if len(values) > 3 else "")
    else:
        years = sorted(analytical["Year"].unique().tolist())
        label = str(years[0]) if len(years) == 1 else f"{years[0]}–{years[-1]}"
    if analytical["Year"].nunique() > 1 and period_col is None:
        years = sorted(analytical["Year"].unique().tolist())
        label = f"{years[0]}–{years[-1]}"
    return analytical, label


def validate_client_source(source: pd.DataFrame) -> dict:
    """Return concise quality diagnostics before feature engineering."""
    required = ANALYTICAL_COLUMNS
    missing = [column for column in required if column not in source.columns]
    return {
        "rows": int(len(source)),
        "columns": int(len(source.columns)),
        "missing_columns": missing,
        "missing_cells": int(source[required].isna().sum().sum()) if not missing else None,
        "duplicate_rows": int(source.duplicated().sum()),
        "years": sorted(pd.to_numeric(source["Year"], errors="coerce").dropna().astype(int).unique().tolist())
        if "Year" in source.columns else [],
    }
