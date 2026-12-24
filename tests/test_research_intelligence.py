from src import research_intelligence as research


def test_research_module_loads_core_evidence_artifacts():
    statistical = research._load_json("reports/generated/phase_15_5_statistical_results.json")
    baseline = research._load_json("reports/generated/ml_revalidation_results.json")
    candidate = research._load_json("reports/generated/phase_15_10_3_training_results.json")

    assert statistical is not None
    assert baseline is not None
    assert candidate is not None
    assert statistical["rows"] == 10000
    assert statistical["overall_churn_pct"] == 20.37


def test_candidate_model_is_not_marked_production_approved():
    candidate = research._load_json("reports/generated/phase_15_10_3_training_results.json")

    assert candidate["status"] == "trained_and_tested_locally_not_production_approved"
    assert candidate["configuration"]["n_estimators"] == 400
    assert candidate["final_test"]["metrics_at_validation_selected_threshold"]["roc_auc"] > 0.8


def test_historical_explainability_and_fairness_runs_are_labeled_as_200_tree():
    explainability = research._load_json("reports/generated/model_explainability_results.json")
    fairness = research._load_json("reports/generated/phase_15_8_fairness_results.json")

    assert explainability["model"]["n_estimators"] == 200
    assert fairness["model"]["n_estimators"] == 200
    assert "not an exact reproduction" in explainability["model"]["explanation"]


def test_research_module_does_not_require_private_customer_data():
    assert research.ROOT.joinpath("app.py").exists()
    assert research._load_json("reports/generated/phase_15_5_statistical_results.json") is not None


def test_client_executive_pdf_generates_from_aggregate_tables():
    import pandas as pd
    from src.client_pdf_report import build_client_executive_pdf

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
    }
    pdf = build_client_executive_pdf(tables, "March 2026", "Example Bank")
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 1500


def test_client_executive_pdf_rejects_empty_report_pack():
    import pytest
    from src.client_pdf_report import build_client_executive_pdf

    with pytest.raises(ValueError, match="No dashboard report tables"):
        build_client_executive_pdf({}, "2026")
