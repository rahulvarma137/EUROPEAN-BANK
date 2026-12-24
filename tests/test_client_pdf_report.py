"""Smoke tests for client executive PDF generation."""
import pandas as pd

from src.client_pdf_report import build_client_executive_pdf


def test_client_pdf_is_generated_from_aggregate_report_tables():
    tables = {
        "Filtered KPIs": pd.DataFrame([
            {"Metric": "Customers in view", "Value": 120, "Unit": "customers"},
            {"Metric": "Retention rate", "Value": 82.5, "Unit": "percent"},
            {"Metric": "Churn rate", "Value": 17.5, "Unit": "percent"},
        ]),
        "Country Summary": pd.DataFrame([
            {"Geography": "France", "Customers": 60, "ChurnRate": 12.0},
            {"Geography": "Germany", "Customers": 40, "ChurnRate": 25.0},
        ]),
        "Risk Summary": pd.DataFrame([
            {"RiskFlag": "Inactive", "Customers": 30, "ChurnRate": 31.0},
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
        assert "direct customer identifier" in str(exc)
    else:
        raise AssertionError("Expected customer-level identifier columns to be rejected.")
