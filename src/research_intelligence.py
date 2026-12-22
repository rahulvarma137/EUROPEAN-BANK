"""Evidence-led research, methodology, model and project-history panels."""
from __future__ import annotations

import json
import io
import html
from pathlib import Path

import pandas as pd
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]


def _load_json(relative_path: str):
    path = ROOT / relative_path
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _metric_row(items):
    cols = st.columns(len(items))
    for col, (label, value) in zip(cols, items):
        col.metric(label, value)


_REPORT_TABLE_COUNTER = 0

def show_report_table(data, **kwargs):
    """Display a report table with per-table CSV and Excel downloads."""
    global _REPORT_TABLE_COUNTER
    _REPORT_TABLE_COUNTER += 1
    table_id = f"research_table_{_REPORT_TABLE_COUNTER}"
    st.dataframe(data, **kwargs)
    if isinstance(data, pd.DataFrame) and not data.empty:
        csv_data = data.to_csv(index=False).encode("utf-8-sig")
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            data.to_excel(writer, index=False, sheet_name="Table")
        left, right = st.columns(2)
        with left:
            st.download_button("Download table · CSV", csv_data,
                file_name=f"{table_id}.csv", mime="text/csv",
                key=f"{table_id}_csv", use_container_width=True)
        with right:
            st.download_button("Download table · Excel", excel_buffer.getvalue(),
                file_name=f"{table_id}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"{table_id}_xlsx", use_container_width=True)

def render_research_intelligence():
    st.divider()
    st.title("Research & Project Intelligence")
    st.caption(
        "Evidence register for the research question, dataset, analytical methods, "
        "statistical evidence, model experiments, governance and documented project work."
    )

    # Report chapters are stacked vertically for natural top-to-bottom reading.
    research_tabs = [
        st.expander("01 · Instructions & Advanced Work", expanded=True),
        st.expander("02 · Data & Feature Engineering", expanded=False),
        st.expander("03 · Statistical Evidence", expanded=False),
        st.expander("04 · Machine Learning & Governance", expanded=False),
        st.expander("05 · Project Journey & Evidence", expanded=False),
        st.expander("06 · Reviewer Improvements & Longitudinal Readiness", expanded=False),
    ]

    with research_tabs[0]:
        st.subheader("Original Instructions + Advanced Work in One Place")
        st.write("Each original project requirement is paired with the additional research or engineering performed beyond the brief, its repository evidence, and an honest completion status.")
        instruction_matrix = [["Customer engagement analysis","EngagementScore, RSI, retention-ratio analysis and inactive high-balance cohort research","Feature register, KPI outputs and statistical results","Complete for retrospective analysis"],["Product utilization analysis","Product Depth Index, product-count cohort validation and product-depth comparisons","KPI specification and cohort outputs","Partial — product identities and actual usage unavailable"],["Customer behaviour analysis","Behavioural segmentation, value segments and relationship-strength indicators","Master-feature revalidation and feature definitions","Complete for available fields"],["Demographic analysis","Age-band and gender cohort research with subgroup comparisons","EDA/KPI and statistical audit records","Complete for descriptive analysis"],["Geographic analysis","Country-level cohort comparison and geographic risk investigation","Country summaries and statistical results","Complete for available countries"],["Financial profile analysis","FinancialValueScore, percentile ranking and high-balance disengagement research","Feature engineering audit and master-feature artifact","Complete as exploratory proxy"],["Customer segmentation","Quartile-based value segments, RSI segments and engagement groups","Feature definitions and master-feature validation","Complete for project-defined segments"],["Churn and retention analysis","Retention-strength indicators, cohort risk comparisons and churn-rate validation","KPI verification and statistical revalidation","Complete for historical outcomes"],["High-value customer analysis","High-balance inactive cohort analysis and relative financial-value scoring","High-balance KPI and feature evidence","Partial — not validated customer lifetime value"],["Statistical analysis","Hypothesis testing, effect-size review, multiple-testing correction and fresh revalidation","Phase 15.5 audit and generated statistical results","Complete for documented tests"],["Root-cause investigation","Risk-cohort exploration and limitation-aware interpretation","Research findings and cohort evidence","Partial — no exit reasons or service history"],["Machine learning","Logistic Regression and Random Forest baseline plus frozen candidate experiment","ML revalidation and candidate training artifacts","Complete for experiments; not production approved"],["Model optimization","Cross-validation, candidate configuration, calibration and threshold experiments","Phase 15.9 and 15.10 audit records","Partial — final operational sign-off pending"],["Customer retention strategy","Evidence-led cohort priorities and retention intervention recommendations","Research report and dashboard insights","Partial — interventions not experimentally tested"],["Business impact analysis","Business-priority cohorts and decision-support interpretation","Executive KPI and cohort summaries","Partial — financial impact not causally measured"],["Research documentation","Explainability, fairness, reproducibility, technical audits and automated tests","Docs, scripts, generated JSON artifacts and test modules","Partial — exact-candidate explainability/fairness reruns pending"]]
        show_report_table(pd.DataFrame(instruction_matrix, columns=["Original project instruction", "Advanced work beyond the instruction", "Repository evidence", "Status / limitation"]), hide_index=True, use_container_width=True)
        st.caption("Product count is not actual product usage; FinancialValueScore is not CLV; historical associations are not causal; model experiments are not production approval.")
        with st.expander("Complete Formula Library — Data, KPIs & Segmentation", expanded=True):
            formula_rows = [
                ("Overall churn rate", "Exited customers ÷ total customers × 100"),
                ("Retention rate", "Retained customers ÷ total customers × 100 = (1 − mean(Exited)) × 100"),
                ("Cohort churn rate", "Exited customers in cohort ÷ customers in cohort × 100"),
                ("Cohort retention rate", "Retained customers in cohort ÷ customers in cohort × 100"),
                ("Average products", "Σ NumOfProducts ÷ number of customers"),
                ("Average tenure", "Σ Tenure ÷ number of customers"),
                ("Age group", "18–25, 26–35, 36–45, 46–55, 56–65, 66+ (right-closed pandas cut intervals)"),
                ("FinancialValueScore", "0.50 × rank_pct(Balance) + 0.30 × rank_pct(EstimatedSalary) + 0.20 × rank_pct(CreditScore)"),
                ("CustomerValueSegment", "Quartile rank of FinancialValueScore using qcut: Low / Moderate / High / Premium"),
                ("EngagementScore", "50 × IsActiveMember + 10 × min(NumOfProducts, 3) + 2 × Tenure"),
                ("Relationship Strength Index (RSI)", "60 × IsActiveMember + 10 × NumOfProducts"),
                ("High-balance threshold", "Q75(Balance) = 75th percentile of the full loaded reference population"),
                ("HighBalance flag", "1 if Balance ≥ full-population Q75(Balance), otherwise 0"),
                ("RiskFlag priority", "Exited → High-balance inactive → Inactive → Single-product → Monitor (first matching rule)"),
                ("Engagement Retention Ratio", "Retention_active ÷ Retention_inactive"),
                ("Engagement churn gap", "Churn_inactive − Churn_active (percentage points)"),
                ("Product Depth Index", "Mean(NumOfProducts | Exited=0) ÷ Mean(NumOfProducts | Exited=1)"),
                ("High-Balance Disengagement Rate", "Inactive customers with Balance ≥ Q75 ÷ all customers with Balance ≥ Q75 × 100"),
                ("Credit Card Stickiness Score", "(Retention_card owners − Retention_non-owners) × 100 (percentage points)"),
                ("Mean RSI", "Σ(60 × IsActiveMember + 10 × NumOfProducts) ÷ N"),
                ("High-value disengagement", "Inactive customers with FinancialValueScore ≥ full-population Q75 ÷ all customers with FinancialValueScore ≥ full-population Q75 × 100"),
                ("Risk cohort churn", "Exited customers in defined risk cohort ÷ all customers in that risk cohort × 100"),
            ]
            show_report_table(pd.DataFrame(formula_rows, columns=["Metric / feature", "Formula / rule"]), hide_index=True, use_container_width=True)
            st.caption("rank_pct uses percentile ranks with average tie handling. qcut creates approximately equal-frequency groups; duplicate cut points may reduce the number of segments.")

        with st.expander("Statistical Research & Machine Learning Formulas"):
            research_formulas = [
                ("Chi-square statistic", "χ² = Σ((Observed − Expected)² ÷ Expected), Expected = row total × column total ÷ grand total"),
                ("Cramér’s V", "V = √(χ² ÷ (N × min(r−1, c−1)))"),
                ("Benjamini–Hochberg FDR", "Sort p-values p(1)…p(m); find largest k with p(k) ≤ (k ÷ m) × α; flag ranks ≤ k"),
                ("Wilson 95% confidence interval", "Score-based 95% interval for a binomial cohort churn proportion; calculated with the Wilson method."),
                ("Newcombe 95% confidence interval", "95% hybrid-score interval for the difference between two independent churn proportions, built from Wilson intervals and reported in percentage points."),
                ("Accuracy", "(TP + TN) ÷ (TP + TN + FP + FN)"),
                ("Precision", "TP ÷ (TP + FP)"),
                ("Recall / Sensitivity", "TP ÷ (TP + FN)"),
                ("F1 score", "2 × (Precision × Recall) ÷ (Precision + Recall)"),
                ("Specificity", "TN ÷ (TN + FP)"),
                ("Brier score", "Mean((predicted probability − actual binary outcome)²)"),
                ("ROC-AUC", "Area under the Receiver Operating Characteristic curve (TPR against FPR across thresholds)"),
                ("Average Precision", "Σ((Recall_n − Recall_(n−1)) × Precision_n) across ranked thresholds"),
                ("Cross-validation mean", "Arithmetic mean of fold-level validation metric scores"),
                ("Cross-validation standard deviation", "Sample standard deviation of fold-level validation metric scores"),
                ("Train / validation / test split", "60% / 20% / 20%, stratified by target for the frozen candidate experiment"),
                ("Selected classification threshold", "Threshold selected using validation data; final test set reserved for final evaluation"),
            ]
            show_report_table(pd.DataFrame(research_formulas, columns=["Method / metric", "Formula / definition"]), hide_index=True, use_container_width=True)
            st.caption("TP=true positive, TN=true negative, FP=false positive, FN=false negative, N=sample size. ROC-AUC and threshold-based metrics summarize model discrimination/classification; they do not establish causal validity or production readiness.")

        with st.expander("Filter, Aggregation & Validation Rules"):
            st.markdown(
                "- Filtered view = selected geography ∩ product-count range ∩ minimum balance ∩ minimum estimated salary ∩ selected engagement rule.\n"
                "- Customer count = number of rows in the selected cohort; exited count = Σ Exited; retained count = N − exited count.\n"
                "- Group summaries calculate cohort counts, mean financial attributes, retention and churn from the currently selected rows.\n"
                "- Source validation requires exactly 14 original columns, no missing cells, no duplicate rows, unique CustomerId, Year=2025, finite numeric values, and binary 0/1 flags.\n"
                "- HighBalance and high-value thresholds remain anchored to the full loaded dataset, even when dashboard filters change.\n"
            )

        st.warning("These are the formulas implemented in the repository’s data pipeline, KPI engine and research workflow. Project-defined scores are exploratory proxies, not official bank measures; they should not be used alone for customer eligibility or adverse decisions.")
        st.subheader("Dashboard Output-to-Formula Map — All 16 Analytical Sections")
        st.write("This register connects every dashboard section to its displayed outputs and the calculations that produce them. Values recalculate for the selected dashboard view unless a formula explicitly uses the full loaded population.")
        dashboard_map = [["01 · Customer Overview","Customer count; total/average/median balance; average salary, credit score, age, tenure and products; profile distributions","Count=N; total(X)=ΣX; mean(X)=ΣX/N; median(X)=Q50(X); cohort share=N_cohort/N×100"],["02 · Retention Intelligence","Retained/exited counts; retention and churn rates; activity-group outcomes","Exited=ΣExited; retained=N−Exited; churn=mean(Exited)×100; retention=(1−mean(Exited))×100"],["03 · Churn Intelligence","Cohort customer/exit counts and churn comparison","For cohort g: N_g=count(g); exits_g=ΣExited_g; churn_g=exits_g/N_g×100"],["04 · Geography Analysis","Country customer distribution, exits, churn, retention and average measures","Country share=N_country/N×100; churn=exits_country/N_country×100; retention=100−churn; mean(X)=ΣX_country/N_country"],["05 · Gender Analysis","Customer counts and observed churn by gender","Gender share=N_gender/N×100; gender churn=exits_gender/N_gender×100"],["06 · Age Cohort Analysis","Age-band counts, exits, churn and retention","Fixed AgeGroup bands; age-band churn=exits_band/N_band×100; retention=100−churn"],["07 · Engagement Analysis","Active/inactive cohort counts, EngagementScore and churn comparison","EngagementScore=50×IsActiveMember+10×min(NumOfProducts,3)+2×Tenure; cohort churn=exits/N_cohort×100"],["08 · Product Intelligence","Product-count distribution, cohort churn, average product depth and index","Product share=N_product/N×100; churn=exits_product/N_product×100; mean depth=ΣNumOfProducts/N; index=mean products retained/mean products exited"],["09 · Financial Overview","Total, average and median customer balance, salary and credit score","Total(X)=ΣX; mean(X)=ΣX/N; median(X)=Q50(X); Qp(X)=pth percentile"],["10 · Premium Intelligence","FinancialValueScore, value segments, segment counts and churn","Score=.50×rank_pct(Balance)+.30×rank_pct(EstimatedSalary)+.20×rank_pct(CreditScore); qcut(score,4)"],["11 · Customer Value","Value-score distribution and segment outcomes","Percentile ranks across full population; equal-frequency quartiles; segment churn=exits_segment/N_segment×100"],["12 · RSI Intelligence","RSI, mean RSI and churn association","RSI=60×IsActiveMember+10×NumOfProducts; mean RSI=ΣRSI/N; cohort churn=exits_group/N_group×100"],["13 · High-Balance Risk","Balance Q75, high-balance count, inactive count, disengagement and cohort churn","Q75=75th percentile(Balance); HighBalance=Balance≥Q75; disengagement=inactive_high_balance/high_balance×100; cohort churn=exits_inactive_high_balance/inactive_high_balance×100"],["14 · Credit Card Analysis","Card-owner/non-owner counts, ownership penetration, churn, retention and stickiness","Penetration=card_owners/N×100; card churn=exits_card/N_card×100; stickiness=(retention_card−retention_noncard)×100 pp"],["15 · Risk Intelligence","Counts and churn for Exited, High-balance inactive, Inactive, Single-product and Monitor flags","Ordered rules: Exited → inactive & HighBalance → Inactive → NumOfProducts=1 → Monitor; cohort churn=exits_flag/N_flag×100"],["16 · Retention Strategy","Priority cohort sizes, exits, churn and intervention success measures","Cohort churn=exits_g/N_g×100; uplift=retention_treatment−retention_control; cost per incremental retained=cost/incremental retained"]]
        show_report_table(pd.DataFrame(dashboard_map, columns=["Dashboard section", "Displayed outputs", "Calculation used"]), hide_index=True, use_container_width=True)
        st.caption("Bar-chart height represents customer count and colour represents cohort churn. Tables use the same cohort aggregations. Percentages are rates; percentage-point differences are absolute differences between rates. Empty cohorts are N/A or omitted, not interpreted as zero risk.")
        st.subheader("Output interpretation rules")
        st.markdown("- Counts are customer/row counts in the current filtered view.\n- Rates use the named cohort as denominator unless stated otherwise.\n- Means and medians use selected records.\n- FinancialValueScore, RSI and EngagementScore are exploratory indicators, not profit measures or validated churn probabilities.\n- Statistical and ML metrics are separate from descriptive dashboard KPIs and are documented with their experiment artifacts.")
        st.divider()
        st.subheader("Business problem and research objectives")
        st.markdown(
            """
            **Core question:** how are customer engagement signals and product depth
            associated with customer exits, and which customer cohorts merit further
            retention investigation?

            **Research objectives**
            - Describe the customer base and establish a reproducible data-quality baseline.
            - Compare retention across activity, product-count, geography, age and other cohorts.
            - Examine financially higher-ranked but inactive customers as a potential silent-churn group.
            - Define transparent project KPIs and exploratory relationship/engagement indicators.
            - Test whether statistical associations are present and assess predictive-model experiments
              without presenting them as causal or production-approved.
            """
        )
        st.subheader("Research scope and boundaries")
        st.write(
            "The available source is a retrospective 2025 customer-level dataset. It contains "
            "demographic, balance, salary, credit-score, product-count, card-ownership, activity "
            "and exit fields. It does not contain transaction history, named products, channel "
            "activity, complaints, service contacts, campaign exposure or exit reasons."
        )
        st.info(
            "This is an independent educational analytics project. It is not an official bank "
            "audit, bank-endorsed research study, causal evaluation or operational decision system."
        )
        st.subheader("Research questions")
        questions = [
            ("RQ1", "Does recorded activity status differ alongside observed churn?"),
            ("RQ2", "How does churn vary across product-count cohorts?"),
            ("RQ3", "Are there geographic and age-cohort differences in observed churn?"),
            ("RQ4", "How many upper-balance customers are inactive, and what is their observed churn?"),
            ("RQ5", "How do transparent baseline models compare on held-out churn prediction?"),
            ("RQ6", "What explainability, subgroup and calibration checks remain necessary before any operational use?"),
        ]
        show_report_table(pd.DataFrame(questions, columns=["ID", "Research question"]), hide_index=True, use_container_width=True)

    with research_tabs[1]:
        st.subheader("Dataset and validation record")
        _metric_row([
            ("Source records", "10,000"),
            ("Source columns", "14"),
            ("Missing cells", "0"),
            ("Duplicate rows", "0"),
            ("Reporting period", "2025"),
        ])
        st.write(
            "The approved CSV is uploaded by the viewer or supplied from a private local path. "
            "CustomerId and Surname are used only for structural validation; they are not rendered. "
            "Uploaded records are processed in memory and are not committed to this repository."
        )
        st.subheader("Feature engineering register")
        features = [
            ("FinancialValueScore", "0.50 × percentile rank(Balance) + 0.30 × percentile rank(EstimatedSalary) + 0.20 × percentile rank(CreditScore)", "Exploratory relative-value proxy; not profitability or lifetime value."),
            ("CustomerValueSegment", "Equal-frequency quartiles of FinancialValueScore", "Low / Moderate / High / Premium; relative to this dataset."),
            ("EngagementScore", "50 × IsActiveMember + 10 × min(NumOfProducts, 3) + 2 × Tenure", "Exploratory proxy; source lacks transaction and channel activity."),
            ("RSI", "60 × IsActiveMember + 10 × NumOfProducts", "Exploratory relationship-strength proxy; not a retention probability."),
            ("HighBalance", "Balance at or above full-dataset 75th percentile", "Threshold fixed against the full loaded population, not the filtered view."),
        ]
        show_report_table(pd.DataFrame(features, columns=["Derived feature", "Operational definition", "Interpretation / limitation"]), hide_index=True, use_container_width=True)
        st.caption(
            "The dashboard's KPI formulas are operational implementation definitions where "
            "the project brief names a KPI but does not prescribe a complete mathematical formula."
        )
        st.subheader("Five required project KPIs")
        kpis = [
            ("Engagement Retention Ratio", "Active retention rate ÷ inactive retention rate", "1.172"),
            ("Product Depth Index", "Mean products among retained ÷ mean among exited", "1.047"),
            ("High-Balance Disengagement Rate", "Inactive upper-balance customers ÷ all upper-balance customers", "49.88%"),
            ("Credit Card Stickiness Score", "Card-owner retention minus non-owner retention", "+0.63 pp"),
            ("Relationship Strength Index", "Mean of 60 × activity + 10 × product count", "46.21"),
        ]
        show_report_table(pd.DataFrame(kpis, columns=["KPI", "Operational definition", "Full-dataset reference"]), hide_index=True, use_container_width=True)

    with research_tabs[2]:
        st.subheader("Statistical hypothesis testing")
        stats = _load_json("reports/generated/phase_15_5_statistical_results.json")
        if not stats:
            st.warning("Statistical result artifact is not available in this deployment.")
        else:
            _metric_row([
                ("Records analysed", f"{stats.get('rows', 0):,}"),
                ("Overall exit rate", f"{stats.get('overall_churn_pct', 0):.2f}%"),
                ("Multiple testing", "BH-FDR"),
            ])
            st.caption(stats.get("interpretation_note", ""))
            rows = []
            for variable, result in stats.get("tests", {}).items():
                rows.append({
                    "Variable": variable,
                    "Chi-square": result.get("chi_square"),
                    "Degrees of freedom": result.get("df"),
                    "p-value": result.get("p_value"),
                    "Cramer's V": result.get("cramers_v"),
                })
            if rows:
                show_report_table(pd.DataFrame(rows), hide_index=True, use_container_width=True)
            st.markdown("**Selected cohort evidence**")
            st.caption(
                "Cohort churn rates include Wilson 95% confidence intervals. "
                "Difference vs rest includes Newcombe 95% confidence intervals in percentage points; "
                "one-vs-rest p-values are adjusted using Benjamini–Hochberg FDR."
            )
            for variable in ["IsActiveMember", "Geography", "Gender", "NumOfProducts", "AgeBand", "HasCrCard"]:
                result = stats.get("tests", {}).get(variable, {})
                groups = result.get("groups", [])
                if groups:
                    st.markdown(f"**{variable}**")
                    group_frame = pd.DataFrame(groups).copy()
                    if "wilson_95ci_pct" in group_frame:
                        group_frame["Wilson 95% CI (churn)"] = group_frame["wilson_95ci_pct"].apply(
                            lambda ci: f"{ci[0]:.2f}%–{ci[1]:.2f}%" if isinstance(ci, list) and len(ci) == 2 else "—"
                        )
                        group_frame.drop(columns=["wilson_95ci_pct"], inplace=True)
                    if "newcombe_95ci_vs_rest_pp" in group_frame:
                        group_frame["Newcombe 95% CI (vs rest, pp)"] = group_frame["newcombe_95ci_vs_rest_pp"].apply(
                            lambda ci: f"{ci[0]:.2f} to {ci[1]:.2f}" if isinstance(ci, list) and len(ci) == 2 else "—"
                        )
                        group_frame.drop(columns=["newcombe_95ci_vs_rest_pp"], inplace=True)
                    show_report_table(group_frame, hide_index=True, use_container_width=True)
        st.warning(
            "Statistical significance does not establish causation. Cohort results are unadjusted "
            "for all potential confounders; small cohorts require extra caution."
        )

    with research_tabs[3]:
        st.subheader("Model comparison — historical baseline")
        baseline = _load_json("reports/generated/ml_revalidation_results.json")
        if baseline:
            models = baseline.get("models", {})
            rows = []
            for key, label in [("logistic_regression", "Logistic Regression"), ("random_forest", "Random Forest")]:
                test = models.get(key, {}).get("test", {})
                cv = models.get(key, {}).get("train_cv_3fold_roc_auc", {})
                if test:
                    rows.append({
                        "Model": label,
                        "Accuracy": test.get("accuracy"),
                        "Precision": test.get("precision_churn"),
                        "Recall": test.get("recall_churn"),
                        "F1": test.get("f1_churn"),
                        "ROC-AUC": test.get("roc_auc"),
                        "Average precision": test.get("average_precision"),
                        "Brier": test.get("brier_score"),
                        "CV ROC-AUC": cv.get("mean"),
                    })
            if rows:
                show_report_table(pd.DataFrame(rows), hide_index=True, use_container_width=True)
            st.caption("This is the separate 80/20 baseline comparison, not the later 400-tree candidate experiment.")
        st.subheader("400-tree candidate — Phase 15.10.3")
        candidate = _load_json("reports/generated/phase_15_10_3_training_results.json")
        if candidate:
            test = candidate.get("final_test", {}).get("metrics_at_validation_selected_threshold", {})
            config = candidate.get("configuration", {})
            _metric_row([
                ("Candidate", config.get("estimator", "Random Forest")),
                ("Trees", str(config.get("n_estimators", "—"))),
                ("Test ROC-AUC", f"{test.get('roc_auc', 0):.3f}"),
                ("Test F1", f"{test.get('f1_churn', 0):.3f}"),
                ("Selected threshold", f"{candidate.get('threshold_selection', {}).get('selected_threshold', 0):.3f}"),
            ])
            st.write(
                f"Validation design: stratified 60/20/20 split; "
                f"{candidate.get('cross_validation', {}).get('method', 'training-only cross-validation')}."
            )
            st.write(
                f"Final test precision: {test.get('precision_churn', 0):.1%}; "
                f"recall: {test.get('recall_churn', 0):.1%}; "
                f"average precision: {test.get('average_precision', 0):.3f}; "
                f"Brier score: {test.get('brier_score', 0):.3f}."
            )
            st.caption("The candidate is locally trained and evaluated, but is not production-approved. Its private model artifact is not stored in GitHub.")
        st.subheader("Explainability and fairness evidence — historical model runs")
        explain = _load_json("reports/generated/model_explainability_results.json")
        fairness = _load_json("reports/generated/phase_15_8_fairness_results.json")
        if explain:
            st.caption(
                f"Phase 15.7 explainability used {explain.get('model', {}).get('n_estimators', '—')}-tree "
                f"Random Forest (ROC-AUC {explain.get('test_roc_auc', 0):.3f}); this is not the exact 400-tree candidate."
            )
            importance = explain.get("native_feature_importance", {})
            if importance:
                show_report_table(
                    pd.DataFrame([{"Feature": k, "Importance": v} for k, v in importance.items()])
                    .sort_values("Importance", ascending=False),
                    hide_index=True, use_container_width=True,
                )
        if fairness:
            st.caption(
                f"Phase 15.8 subgroup audit used a {fairness.get('model', {}).get('n_estimators', '—')}-tree "
                "model at threshold 0.50. It is historical subgroup evidence, not a legal fairness determination."
            )
            st.write("Observed max-minus-min subgroup gaps:")
            st.json(fairness.get("gaps", {}))
        st.warning(
            "Exact-candidate explainability and fairness reruns remain a closure item. "
            "Calibration/threshold experiments use distinct designs and must not be merged into one scorecard. "
            "No model is approved for automated customer decisions."
        )

    with research_tabs[4]:
        st.subheader("Project journey and evidence register")
        phases = [
            ("15.1", "Repository foundation and project structure", "Audit document present"),
            ("15.2", "Dataset quality audit", "Audit document present"),
            ("15.3", "Data cleaning and feature engineering", "Audit document present"),
            ("15.4", "EDA and KPI verification", "Audit document present"),
            ("15.5", "Statistical hypothesis testing and revalidation", "Audit documents and generated results present"),
            ("15.6", "ML model verification and revalidation", "Audit documents and baseline results present"),
            ("15.7", "Model explainability", "Historical 200-tree result; exact candidate rerun pending"),
            ("15.8", "Bias, fairness and responsible AI", "Historical 200-tree result; exact candidate rerun pending"),
            ("15.9", "Calibration, threshold and deployment-readiness review", "Multiple distinct experiments documented; production approval pending"),
            ("15.10", "Final project quality and candidate configuration audit", "Documentation baseline present; end-to-end sign-off pending"),
        ]
        show_report_table(pd.DataFrame(phases, columns=["Phase", "Workstream", "Evidence status"]), hide_index=True, use_container_width=True)
        st.subheader("Repository evidence")
        evidence = [
            ("Dashboard specification", "docs/16_POINT_DASHBOARD_IMPLEMENTATION.md"),
            ("Bank profile framework", "docs/BANK_PROFILE_FRAMEWORK.md"),
            ("Dataset QA report", "docs/UPLOADED_DATASET_DASHBOARD_QA_REPORT.md"),
            ("Final quality audit", "docs/PHASE_15_10_FINAL_PROJECT_QUALITY_DOCUMENTATION_AUDIT.md"),
            ("Candidate configuration audit", "docs/PHASE_15_10_3_CANDIDATE_MODEL_CONFIGURATION_FREEZE_AUDIT.md"),
            ("Statistical result artifact", "reports/generated/phase_15_5_statistical_results.json"),
            ("Model comparison artifact", "reports/generated/ml_revalidation_results.json"),
            ("Candidate training artifact", "reports/generated/phase_15_10_3_training_results.json"),
            ("Explainability artifact", "reports/generated/model_explainability_results.json"),
            ("Fairness artifact", "reports/generated/phase_15_8_fairness_results.json"),
        ]
        for label, path in evidence:
            target = ROOT / path
            if target.exists():
                st.markdown(f"- **{label}** — `{path}`")
            else:
                st.markdown(f"- {label} — file not present in this deployment: `{path}`")
        st.subheader("Open closure items")
        st.markdown(
            """
            - Re-run explainability and subgroup fairness on the exact frozen 400-tree candidate.
            - Reconcile the separate calibration experiments and select any operational threshold only
              with explicit business costs and a validation/test separation.
            - Complete clean-environment app verification and desktop/tablet/mobile visual QA.
            - Complete final release review; retain the privacy boundary and no-login viewer experience.
            """
        )
        st.caption(
            "Phase labels summarize the repository's Phase 15 audit sequence; they do not imply that "
            "every workstream is fully signed off. Refer to each linked repository document for its exact scope."
        )

    with research_tabs[5]:
        st.subheader("Reviewer improvement register")
        reviewer_matrix = [
            {
                "Reviewer improvement": "Separate product ownership from actual utilization",
                "Current implementation": "Product count and HasCrCard are treated as recorded ownership/depth indicators only.",
                "Evidence available": "NumOfProducts, HasCrCard and historical Exited outcome.",
                "Evidence missing": "Product names, transaction counts, balances by product, spend, active-use dates and channel activity.",
                "Status": "Partially addressable with current snapshot; true utilization requires new source data.",
            },
            {
                "Reviewer improvement": "Keep FinancialValueScore as an exploratory proxy",
                "Current implementation": "Weighted percentile ranks: 50% Balance, 30% EstimatedSalary and 20% CreditScore.",
                "Evidence available": "Cross-sectional relative ranking within the loaded 2025 cohort.",
                "Evidence missing": "Revenue, funding cost, servicing cost, margin, fees, customer tenure cash flows and lifetime horizon.",
                "Status": "Proxy limitation documented; not profitability, CLV or bank contribution.",
            },
            {
                "Reviewer improvement": "Support group comparisons with statistical evidence",
                "Current implementation": "Chi-square association tests, Cramer's V, Wilson 95% intervals, Newcombe difference intervals and BH-FDR one-vs-rest tests.",
                "Evidence available": "2025 subgroup counts and observed exit labels.",
                "Evidence missing": "Adjustment for all confounders and prospective/causal intervention evidence.",
                "Status": "Retrospective statistical evidence; interpretation remains associational.",
            },
            {
                "Reviewer improvement": "Add multiple reporting periods",
                "Current implementation": "A tested longitudinal analysis foundation accepts dated customer-period records and returns aggregate period/transition summaries.",
                "Evidence available": "One 2025 snapshot with no stable customer identifier in the public dashboard cohort.",
                "Evidence missing": "At least two periods and a stable pseudonymous customer key repeated across periods.",
                "Status": "Not estimable from current data; longitudinal results intentionally not fabricated.",
            },
        ]
        show_report_table(pd.DataFrame(reviewer_matrix), hide_index=True, use_container_width=True)

        st.subheader("Product ownership is not product utilization")
        product_evidence = [
            ("Recorded product depth", "NumOfProducts", "Count of products recorded for a customer in the snapshot.", "Available"),
            ("Credit-card ownership", "HasCrCard", "Binary card ownership flag; does not show whether a card was used.", "Available"),
            ("Product identity / mix", "ProductId or ProductType", "Which specific products the customer holds.", "Not available"),
            ("Transaction frequency", "TransactionCount / ActiveUseDays", "How often each product is actually used.", "Not available"),
            ("Spend / transaction value", "TransactionAmount / Spend", "Customer activity and value generated through product use.", "Not available"),
            ("Recency / channel activity", "LastUsedDate / ChannelEvents", "When and where the product was last used.", "Not available"),
        ]
        show_report_table(pd.DataFrame(
            product_evidence,
            columns=["Concept", "Suggested source field", "Meaning", "Current dataset"],
        ), hide_index=True, use_container_width=True)
        st.info(
            "The dashboard may compare churn by recorded product count, but it must not label "
            "that result as transaction-based utilization, card usage, engagement frequency or product stickiness."
        )

        st.subheader("Financial value score — interpretation guardrail")
        st.code(
            "FinancialValueScore = 0.50 × percentile_rank(Balance) "
            "+ 0.30 × percentile_rank(EstimatedSalary) "
            "+ 0.20 × percentile_rank(CreditScore)",
            language="text",
        )
        st.warning(
            "This score ranks customers relative to the observed sample using three available fields. "
            "It is not profit, revenue, margin, assets under management, customer lifetime value (CLV), "
            "or a validated prediction of future contribution."
        )

        st.subheader("Longitudinal data required for genuine retention trends")
        longitudinal_readiness = [
            ("ReportingPeriod", "Monthly or quarterly period-end date", "Required"),
            ("CustomerKey", "Stable pseudonymous ID, consistent across periods", "Required"),
            ("Exited", "Clearly defined period exit event / status", "Required"),
            ("Product ownership snapshot", "Product type and effective start/end dates", "Recommended"),
            ("Product activity", "Transaction count, active-use days and last-used date", "Recommended"),
            ("Service / intervention history", "Contact, complaint, campaign exposure and response", "Recommended"),
        ]
        show_report_table(pd.DataFrame(
            longitudinal_readiness,
            columns=["Field", "Definition", "Requirement"],
        ), hide_index=True, use_container_width=True)
        st.caption(
            "The longitudinal helper rejects a single-period file, duplicate customer-period rows, "
            "missing identifiers and unparseable dates. It returns aggregate period churn and "
            "repeat-customer transition summaries only; customer identifiers are not returned."
        )
        st.warning(
            "Current reporting period: 2025 only. A real 2024–2026 retention trend cannot be calculated "
            "from this one-year snapshot. No synthetic periods or customer histories are added."
        )

    st.divider()
    st.subheader("Complete Project Report — View & Download")
    st.caption(
        "One consolidated research pack: project instructions, advanced work, feature engineering, "
        "all dashboard formulas, statistical/ML metric definitions, output-to-formula map and project phases."
    )
    report_frames = {
        "Executive Summary": pd.DataFrame([
            {"Topic": "Research question", "Report detail": "How are customer engagement signals and recorded product depth associated with customer exits, and which cohorts merit further retention investigation?"},
            {"Topic": "Dataset", "Report detail": "10,000 de-identified customer records; reporting year 2025; 12 public source fields."},
            {"Topic": "Methods", "Report detail": "Data validation, feature engineering, descriptive cohort analysis, statistical hypothesis testing, baseline ML experiments, explainability and subgroup review."},
            {"Topic": "Key limitation", "Report detail": "The source is a retrospective snapshot; it has no transaction history, service contacts, campaign exposure or exit reasons."},
            {"Topic": "Responsible use", "Report detail": "Exploratory scores and historical associations are not validated probabilities, causal effects or approved adverse-decision tools."},
            {"Topic": "Completion boundary", "Report detail": "Exact frozen-candidate explainability/fairness reruns, production approval and final end-to-end release QA remain closure items."},
        ])
    }
    candidate_frames = [
        ("Instructions", "instruction_matrix", ["Original project instruction", "Advanced work beyond the instruction", "Repository evidence", "Status / limitation"]),
        ("Formula Library", "formula_rows", ["Metric / feature", "Formula / rule"]),
        ("Research Formulas", "research_formulas", ["Method / metric", "Formula / definition"]),
        ("Dashboard Formula Map", "dashboard_map", ["Dashboard section", "Displayed outputs", "Calculation used"]),
        ("Research Questions", "questions", ["ID", "Research question"]),
        ("Feature Engineering", "features", ["Derived feature", "Operational definition", "Interpretation / limitation"]),
        ("Project KPIs", "kpis", ["KPI", "Operational definition", "Full-dataset reference"]),
        ("Project Phases", "phases", ["Phase", "Workstream", "Evidence status"]),
        ("Reviewer Improvements", "reviewer_matrix", ["Reviewer improvement", "Current implementation", "Evidence available", "Evidence missing", "Status"]),
        ("Product Evidence", "product_evidence", ["Concept", "Suggested source field", "Meaning", "Current dataset"]),
        ("Longitudinal Fields", "longitudinal_readiness", ["Field", "Definition", "Requirement"]),
    ]
    local_values = locals()
    for sheet_name, variable_name, columns in candidate_frames:
        rows = local_values.get(variable_name)
        if rows is not None:
            report_frames[sheet_name] = pd.DataFrame(rows, columns=columns)

    dashboard_pack = st.session_state.get("eb_current_view_report", {})
    for sheet_name, frame in dashboard_pack.items():
        if isinstance(frame, pd.DataFrame):
            report_frames[sheet_name[:31]] = frame.copy()

    workbook_buffer = io.BytesIO()
    with pd.ExcelWriter(workbook_buffer, engine="openpyxl") as writer:
        for sheet_name, frame in report_frames.items():
            frame.to_excel(writer, index=False, sheet_name=sheet_name[:31])
    pdf_buffer = io.BytesIO()
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("ReportTitle", parent=styles["Title"], textColor=colors.HexColor("#831843"), fontSize=19, leading=23)
    heading_style = ParagraphStyle("ReportHeading", parent=styles["Heading2"], textColor=colors.HexColor("#831843"), fontSize=11, leading=14, spaceBefore=9, spaceAfter=5)
    cell_style = ParagraphStyle("ReportCell", parent=styles["BodyText"], fontSize=6.5, leading=8)
    def pdf_text(value):
        text_value = str(value)
        substitutions = {
            "—": "-", "–": "-", "×": " x ", "÷": " / ", "≥": ">=",
            "≤": "<=", "−": "-", "χ²": "chi-square", "χ": "chi",
            "√": "sqrt", "Σ": "sum", "∑": "sum", "α": "alpha",
            "→": "->", "∩": " AND ", "∈": " in ", "’": "'",
            "“": '"', "”": '"', "·": " | ",
        }
        for source_char, replacement_char in substitutions.items():
            text_value = text_value.replace(source_char, replacement_char)
        return text_value.encode("ascii", "replace").decode("ascii")

    story = [
        Paragraph(html.escape(pdf_text("EUROPEAN BANK — CUSTOMER RETENTION INTELLIGENCE")), title_style),
        Paragraph(pdf_text("Complete Project Research, Formula & Methodology Report"), styles["Heading2"]),
        Spacer(1, 5*mm),
        Paragraph(pdf_text("Reporting period: 2025 | Dataset: 10,000 de-identified customer records | Educational analytics demonstration."), styles["BodyText"]),
        Paragraph(pdf_text("Scope note: retrospective associations are not causal findings. FinancialValueScore, RSI and EngagementScore are exploratory proxies; model experiments are not production-approved."), styles["BodyText"]),
        Spacer(1, 4*mm),
    ]
    for sheet_name, frame in report_frames.items():
        story.append(Paragraph(html.escape(pdf_text(sheet_name)), heading_style))
        if frame.empty:
            story.append(Paragraph("No rows available.", styles["BodyText"]))
            continue
        headers = [Paragraph(html.escape(pdf_text(col)), cell_style) for col in frame.columns]
        rows = [headers]
        for row in frame.head(120).itertuples(index=False, name=None):
            rows.append([Paragraph(html.escape(pdf_text(value)), cell_style) for value in row])
        available_width = landscape(A4)[0] - 20*mm
        widths = [available_width / max(1, len(frame.columns))] * len(frame.columns)
        tbl = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#831843")),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), .25, colors.HexColor("#D6B7C7")),
            ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#FFF1F7"), colors.white]),
            ("VALIGN", (0,0), (-1,-1), "TOP"),
            ("LEFTPADDING", (0,0), (-1,-1), 3),
            ("RIGHTPADDING", (0,0), (-1,-1), 3),
            ("TOPPADDING", (0,0), (-1,-1), 3),
            ("BOTTOMPADDING", (0,0), (-1,-1), 3),
        ]))
        story.append(tbl)
        story.append(Spacer(1, 4*mm))
    SimpleDocTemplate(pdf_buffer, pagesize=landscape(A4), rightMargin=10*mm,
        leftMargin=10*mm, topMargin=10*mm, bottomMargin=10*mm).build(story)

    report_left, report_right = st.columns(2)
    with report_left:
        st.download_button(
            "Download complete report · Excel",
            workbook_buffer.getvalue(),
            file_name="European_Bank_Complete_Project_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="complete_project_report_xlsx", use_container_width=True,
        )
    with report_right:
        st.download_button(
            "Download complete report · PDF",
            pdf_buffer.getvalue(),
            file_name="European_Bank_Complete_Project_Report.pdf",
            mime="application/pdf",
            key="complete_project_report_pdf", use_container_width=True,
        )
    with st.expander("Report contents & formula download register", expanded=False):
        st.write("The Excel workbook contains separate sheets for each available report register. Every table above also has its own CSV and Excel download controls.")
        st.write("The PDF is print-ready. Long tables are capped at 120 displayed rows per sheet in the PDF; the Excel workbook retains all rows.")
