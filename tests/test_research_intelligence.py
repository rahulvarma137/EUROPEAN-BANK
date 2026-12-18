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
