from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app.py"
PIPELINE = ROOT / "src" / "data_pipeline.py"
CLIENT_DATA = ROOT / "src" / "client_data.py"


def source():
    return APP.read_text(encoding="utf-8")


def pipeline_source():
    return PIPELINE.read_text(encoding="utf-8")


def test_four_required_core_dashboard_modules_exist():
    text = source()
    for label in [
        "Engagement vs Churn",
        "Product Utilization Impact",
        "High-Value Disengaged Detector",
        "Retention Strength Scoring",
    ]:
        assert label in text


def test_all_sixteen_analytical_sections_are_defined_once():
    text = source()
    matches = re.findall(r'^\s*section\((\d+),', text, flags=re.MULTILINE)
    assert [int(value) for value in matches] == list(range(1, 17))


def test_required_user_controls_exist():
    text = source()
    for control in [
        'st.selectbox("Geography"',
        '"Engagement profile"',
        '"Product count range"',
        '"Minimum balance threshold"',
        '"Minimum estimated salary threshold"',
    ]:
        assert control in text


def test_dataset_quality_gate_and_privacy_language_exist():
    text = source()
    for required in [
        "CustomerId",
        "Surname",
        "identifiers are never rendered",
        "never written to this repository",
    ]:
        assert required.lower() in text.lower()

    pipeline = pipeline_source().lower()
    for required in [
        "source contains missing values",
        "identical analytical profiles can belong to different customers",
        "must contain only 0/1 values",
    ]:
        assert required in pipeline

    client_data = CLIENT_DATA.read_text(encoding="utf-8").lower()
    assert "repeated customer ids" in client_data

    # Do not reject separate customers merely because their analytical fields match.
    assert "Customer ID uniqueness validated when supplied" in text
    assert "data.duplicated()" not in text


def test_filter_stable_population_thresholds_are_used():
    text = source()
    assert "calculate_project_kpis(view, reference_df=df)" in text
    assert 'df["FinancialValueScore"].quantile(.75)' in text
    assert 'view["FinancialValueScore"].quantile(.75)' not in text


def test_five_project_kpi_outputs_are_referenced_in_dashboard():
    text = source()
    for key in [
        "engagement_retention_ratio",
        "product_depth_index",
        "high_balance_disengagement_rate_pct",
        "credit_card_stickiness_score_pp",
        "relationship_strength_index_mean",
    ]:
        assert key in text


def test_no_login_or_authentication_requirement_added():
    text = source().lower()
    assert "st.login(" not in text
    assert "st.user" not in text


def test_client_report_page_offers_aggregate_downloads():
    report_page = (ROOT / "pages" / "02_Project_Reports.py").read_text(encoding="utf-8")
    assert "Download client report · Excel" in report_page
    assert "Download client report tables · ZIP" in report_page
    assert "build_aggregate_excel_export(current_report, report_period)" in report_page
    assert "build_aggregate_csv_zip_export(current_report)" in report_page
    export_module = (ROOT / "src" / "client_pdf_report.py").read_text(encoding="utf-8")
    assert "Aggregate-only; no customer identifiers" in export_module
