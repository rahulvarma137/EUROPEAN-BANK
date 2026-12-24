"""Smoke and 2025 reference-dataset tests for client executive PDF generation."""
from pathlib import Path
from io import BytesIO
import zipfile

import pandas as pd

from src.client_pdf_report import (build_client_executive_pdf, validate_aggregate_report_tables, _cohort_rows, _wilson_interval, safe_filename_component, unique_export_name, build_aggregate_excel_export, build_aggregate_csv_zip_export, report_tables_fingerprint)
from src.data_pipeline import prepare


def _group_table(frame, column):
    return (
        frame.groupby(column, observed=True, dropna=False)["Exited"]
        .agg(
            Customers="size",
            ExitedCustomers="sum",
            ChurnRate=lambda values: round(float(values.mean()) * 100, 2),
            Retained=lambda values: int(len(values) - values.sum()),
        )
        .reset_index()
    )


def test_client_pdf_is_generated_from_aggregate_report_tables():
    tables = {
        "Filtered KPIs": pd.DataFrame([
            {"Metric": "Customers in view", "Value": 120, "Unit": "customers"},
            {"Metric": "Retention rate", "Value": 82.5, "Unit": "percent"},
            {"Metric": "Churn rate", "Value": 17.5, "Unit": "percent"},
        ]),
        "Country Summary": pd.DataFrame([
            {"Geography": "France", "Customers": 60, "ExitedCustomers": 7, "ChurnRate": 12.0},
            {"Geography": "Germany", "Customers": 40, "ExitedCustomers": 10, "ChurnRate": 25.0},
        ]),
        "Risk Summary": pd.DataFrame([
            {"RiskFlag": "Inactive", "Customers": 30, "ExitedCustomers": 9, "ChurnRate": 31.0},
        ]),
    }
    result = build_client_executive_pdf(
        report_tables=tables,
        reporting_period="March 2026",
        client_name="Example Bank",
    )
    assert result.startswith(b"%PDF")
    assert len(result) > 1500


def test_client_pdf_rejects_empty_report_pack():
    try:
        build_client_executive_pdf({}, reporting_period="2026")
    except ValueError as exc:
        assert "No dashboard report tables" in str(exc)
    else:
        raise AssertionError("Expected an empty report pack to be rejected.")


def test_client_pdf_rejects_customer_identifier_columns():
    tables = {
        "Filtered KPIs": pd.DataFrame([
            {"Metric": "Customers in view", "Value": 2, "Unit": "customers"},
        ]),
        "Customer detail": pd.DataFrame([
            {"CustomerId": 1001, "ChurnRate": 20.0},
        ]),
    }
    try:
        build_client_executive_pdf(
            report_tables=tables,
            reporting_period="March 2026",
            client_name="Example Bank",
        )
    except ValueError as exc:
        assert "customer identifier" in str(exc)
    else:
        raise AssertionError("Expected customer-level identifier columns to be rejected.")


def test_client_pdf_generates_from_real_2025_reference_dataset():
    """Exercise the complete aggregate-to-PDF path with the repository's 2025 data."""
    dataset_path = Path(__file__).resolve().parents[1] / "European_Bank.csv"
    raw = pd.read_csv(dataset_path)
    required = [
        "Year", "CreditScore", "Geography", "Gender", "Age", "Tenure",
        "Balance", "NumOfProducts", "HasCrCard", "IsActiveMember",
        "EstimatedSalary", "Exited",
    ]
    # Identifiers are deliberately excluded before data preparation and aggregation.
    prepared, _ = prepare(raw[required])
    total = int(len(prepared))
    exited = int(prepared["Exited"].sum())
    retained = total - exited
    churn_rate = round(float(prepared["Exited"].mean()) * 100, 2)

    tables = {
        "Filtered KPIs": pd.DataFrame([
            {"Metric": "Customers in view", "Value": total, "Unit": "customers"},
            {"Metric": "Retained customers", "Value": retained, "Unit": "customers"},
            {"Metric": "Exited customers", "Value": exited, "Unit": "customers"},
            {"Metric": "Retention rate", "Value": round(100 - churn_rate, 2), "Unit": "percent"},
            {"Metric": "Churn rate", "Value": churn_rate, "Unit": "percent"},
        ]),
        "Country Summary": _group_table(prepared, "Geography"),
        "Engagement Summary": _group_table(prepared, "ActivityStatus"),
        "Product Summary": _group_table(prepared, "NumOfProducts"),
        "Age Summary": _group_table(prepared, "AgeGroup"),
        "Gender Summary": _group_table(prepared, "Gender"),
        "Value Summary": _group_table(prepared, "CustomerValueSegment"),
        "Risk Summary": _group_table(prepared, "RiskFlag"),
    }

    pdf_bytes = build_client_executive_pdf(
        report_tables=tables,
        reporting_period="2025",
        client_name="European Bank Demo QA",
    )

    assert total == 10_000
    assert exited == 2_037
    assert churn_rate == 20.37
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 5_000



def test_aggregate_export_validator_rejects_identifier_header_variants():
    for column in ("Customer ID", "customer_id", "Customer-ID", "Client Id", "Phone Number", "Date of Birth"):
        try:
            validate_aggregate_report_tables({
                "Unsafe summary": pd.DataFrame([{column: "private-value", "Customers": 1}])
            })
        except ValueError as exc:
            assert "only aggregate tables can be exported" in str(exc)
        else:
            raise AssertionError(f"Expected identifier header {column!r} to be rejected.")


def test_aggregate_export_validator_accepts_grouped_cohort_columns():
    validate_aggregate_report_tables({
        "Country Summary": pd.DataFrame([
            {"Geography": "France", "Customers": 12, "ExitedCustomers": 2, "ChurnRate": 16.67}
        ]),
        "Filtered KPIs": pd.DataFrame([
            {"Metric": "Customers in view", "Value": 12, "Unit": "customers"}
        ]),
    })


def test_aggregate_export_validator_rejects_more_identifier_variants():
    for column in (
        "Customer_ID", "customer id", "Customer-Id", "Account Number",
        "E-mail", "DOB", "National ID", "Passport", "Tax ID",
    ):
        try:
            validate_aggregate_report_tables({
                "Unsafe summary": pd.DataFrame([{column: "private-value"}])
            })
        except ValueError as exc:
            assert "only aggregate tables can be exported" in str(exc)
        else:
            raise AssertionError(f"Expected identifier header {column!r} to be rejected.")


def test_aggregate_export_validator_accepts_customer_segment_dimension():
    validate_aggregate_report_tables({
        "Segment Summary": pd.DataFrame([
            {"Customer Segment": "Premium", "Customers": 15, "ExitedCustomers": 2, "ChurnRate": 13.33}
        ])
    })


def test_aggregate_export_validator_rejects_non_dataframe_entries():
    try:
        validate_aggregate_report_tables({"Unexpected payload": [{"CustomerId": 123}]})
    except ValueError as exc:
        assert "not a DataFrame" in str(exc)
    else:
        raise AssertionError("Expected a non-DataFrame report entry to be rejected.")


def test_wilson_interval_rejects_invalid_or_non_integer_counts():
    assert _wilson_interval(2, 10) is not None
    assert _wilson_interval(2.5, 10) is None
    assert _wilson_interval(2, 10.5) is None
    assert _wilson_interval(11, 10) is None
    assert _wilson_interval(1, float("inf")) is None


def test_cohort_rows_uses_dimension_not_aggregate_metric_as_label():
    tables = {
        "Country Summary": pd.DataFrame([
            {"Customers": 20, "ExitedCustomers": 4, "ChurnRate": 20.0, "Geography": "France"}
        ])
    }
    rows = _cohort_rows(tables)
    assert len(rows) == 1
    assert rows[0]["segment"] == "France"
    assert rows[0]["customers"] == 20
    assert rows[0]["exited"] == 4


def test_pdf_handles_empty_tables_and_missing_kpis_or_cohorts():
    pdf_bytes = build_client_executive_pdf(
        report_tables={
            "Filtered KPIs": pd.DataFrame(),
            "Country Summary": pd.DataFrame(),
            "Risk Summary": pd.DataFrame(),
        },
        reporting_period="Client period",
    )
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 1500



def test_safe_filename_component_handles_untrusted_reporting_periods():
    assert safe_filename_component("FY 2026/Q1: Client") == "FY_2026_Q1_Client"
    assert safe_filename_component("../../") == "report"
    assert safe_filename_component("  ") == "report"
    assert safe_filename_component("FY2026", max_length=4) == "FY20"
    assert safe_filename_component("Quarter 1", fallback="period") == "Quarter_1"



def test_unique_export_names_handle_collisions_and_length_limits():
    used = {"Report_metadata"}
    assert unique_export_name("Country Summary", used) == "Country_Summary"
    assert unique_export_name("Country-Summary", used) == "Country_Summary_2"
    assert unique_export_name("Country Summary", used) == "Country_Summary_3"
    long_name = unique_export_name("A" * 100, used, max_length=31)
    assert len(long_name) <= 31
    assert long_name.casefold() not in {"report_metadata", "country_summary", "country_summary_2", "country_summary_3"}



def test_excel_export_reopens_with_unique_sheets_metadata_and_aggregate_values():
    tables = {
        "Country Summary": pd.DataFrame([
            {"Geography": "France", "Customers": 10, "ExitedCustomers": 2, "ChurnRate": 20.0}
        ]),
        "Country-Summary": pd.DataFrame([
            {"Geography": "Germany", "Customers": 8, "ExitedCustomers": 1, "ChurnRate": 12.5}
        ]),
        "Report metadata": pd.DataFrame([{"Metric": "Rows", "Value": 2}]),
    }
    payload = build_aggregate_excel_export(tables, "April 2026")
    assert payload.startswith(b"PK")
    workbook = pd.ExcelFile(BytesIO(payload), engine="openpyxl")
    assert workbook.sheet_names == [
        "Report_metadata", "Country_Summary", "Country_Summary_2", "Report_metadata_2"
    ]
    metadata = pd.read_excel(BytesIO(payload), sheet_name="Report_metadata")
    assert metadata.loc[0, "Value"] == "April 2026"
    country = pd.read_excel(BytesIO(payload), sheet_name="Country_Summary")
    assert country.loc[0, "Geography"] == "France"
    assert int(country.loc[0, "Customers"]) == 10
    assert not any("customerid" in str(col).lower() for col in country.columns)


def test_csv_zip_export_reopens_with_unique_entries_and_correct_contents():
    tables = {
        "Country Summary": pd.DataFrame([
            {"Geography": "France", "Customers": 10, "ExitedCustomers": 2}
        ]),
        "Country-Summary": pd.DataFrame([
            {"Geography": "Germany", "Customers": 8, "ExitedCustomers": 1}
        ]),
    }
    payload = build_aggregate_csv_zip_export(tables)
    assert payload.startswith(b"PK")
    with zipfile.ZipFile(BytesIO(payload)) as archive:
        assert archive.testzip() is None
        assert archive.namelist() == ["Country_Summary.csv", "Country_Summary_2.csv"]
        france = pd.read_csv(BytesIO(archive.read("Country_Summary.csv")))
        germany = pd.read_csv(BytesIO(archive.read("Country_Summary_2.csv")))
    assert france.loc[0, "Geography"] == "France"
    assert int(france.loc[0, "ExitedCustomers"]) == 2
    assert germany.loc[0, "Geography"] == "Germany"
    assert int(germany.loc[0, "Customers"]) == 8


def test_excel_and_zip_exports_enforce_aggregate_privacy_gate():
    unsafe = {"Customer Summary": pd.DataFrame([{"Customer ID": 123, "Customers": 1}])}
    for exporter, args in (
        (build_aggregate_excel_export, (unsafe, "2026")),
        (build_aggregate_csv_zip_export, (unsafe,)),
    ):
        try:
            exporter(*args)
        except ValueError as exc:
            assert "customer identifier" in str(exc)
        else:
            raise AssertionError("Expected customer-level identifiers to be rejected.")


def test_report_fingerprint_changes_for_period_client_or_table_changes():
    base = {"Country Summary": pd.DataFrame([{"Geography": "France", "Customers": 10}])}
    original = report_tables_fingerprint(base, "2026", "Example Bank")
    assert original == report_tables_fingerprint(base, "2026", "Example Bank")
    assert original != report_tables_fingerprint(base, "2025", "Example Bank")
    assert original != report_tables_fingerprint(base, "2026", "Another Bank")
    changed = {"Country Summary": pd.DataFrame([{"Geography": "France", "Customers": 11}])}
    assert original != report_tables_fingerprint(changed, "2026", "Example Bank")



def test_client_upload_to_aggregate_pdf_end_to_end_uses_client_reporting_period():
    """Exercise client ingestion, shared features, aggregate summaries and PDF output."""
    from src.client_data import prepare_client_source

    source = pd.DataFrame({
        "Year": [2026] * 8,
        "ReportingPeriod": ["2026-04-01"] * 8,
        "CustomerId": [f"CLIENT-{i:03d}" for i in range(8)],
        "CreditScore": [600 + 10 * i for i in range(8)],
        "Geography": ["Jaipur", "Delhi", "Mumbai", "Pune"] * 2,
        "Gender": ["Female", "Male"] * 4,
        "Age": [22, 31, 42, 53, 64, 35, 46, 57],
        "Tenure": list(range(8)),
        "Balance": [1000.0 * (i + 1) for i in range(8)],
        "NumOfProducts": [1, 2, 3, 2, 1, 2, 3, 1],
        "HasCrCard": [0, 1] * 4,
        "IsActiveMember": [1, 0] * 4,
        "EstimatedSalary": [20000.0 + 5000 * i for i in range(8)],
        "Exited": [0, 1] * 4,
    })

    analytical, period = prepare_client_source(source)
    prepared, _ = prepare(analytical)
    total = len(prepared)
    exited = int(prepared["Exited"].sum())
    churn = round(float(prepared["Exited"].mean()) * 100, 2)
    tables = {
        "Filtered KPIs": pd.DataFrame([
            {"Metric": "Customers in view", "Value": total, "Unit": "customers"},
            {"Metric": "Exited customers", "Value": exited, "Unit": "customers"},
            {"Metric": "Churn rate", "Value": churn, "Unit": "percent"},
        ]),
        "Country Summary": _group_table(prepared, "Geography"),
        "Engagement Summary": _group_table(prepared, "ActivityStatus"),
        "Product Summary": _group_table(prepared, "NumOfProducts"),
        "Risk Summary": _group_table(prepared, "RiskFlag"),
    }

    pdf_bytes = build_client_executive_pdf(
        report_tables=tables,
        reporting_period=period,
        client_name="Synthetic Client QA",
    )

    assert period == "April 2026"
    assert total == 8
    assert exited == 4
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 3000
    validate_aggregate_report_tables(tables)
    assert all("CustomerId" not in table.columns for table in tables.values())
