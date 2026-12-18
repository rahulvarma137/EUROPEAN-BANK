# Phase 15.7 — Model Explainability & Feature Importance Audit

**Project:** European Bank — Customer Engagement & Product Utilization Analytics for Retention Strategy  
**Repository:** rahulvarma137/EUROPEAN-BANK  
**Status:** PARTIALLY COMPLETE — research scope and interpretation controls documented; model-specific feature ranking, SHAP outputs and reproducible explanations are not verified.

## 1. Evidence reviewed

The banking research report describes a Random Forest churn-classification workflow, engagement classification, K-Means segmentation, feature importance, model optimization and threshold comparison. However, the reviewed report does not provide a numerical feature-importance ranking, feature-level importance values, a SHAP plot, SHAP values or a reproducible explanation artifact.

The report's listed root-cause themes — inactive customers, single-product customers, age 46–55, Germany and high-balance inactive customers — are descriptive cohort findings. They must not be presented as the Random Forest's learned feature-importance ranking.

The reviewed final research material also states that the work is retrospective/descriptive and that ML reproduction and additional validation are required before external publication.

## 2. Keep three types of evidence separate

| Evidence type | What it answers | Current project evidence |
|---|---|---|
| Descriptive churn analysis | Which observed customer cohorts have higher historical exit rates? | Available in research report |
| Model feature importance | Which inputs were most influential in the fitted model's internal split structure or predictive performance? | Mentioned, but ranking/values not supplied |
| SHAP explanation | How did a feature contribute to a particular model output, and what patterns appear globally? | No banking-project SHAP evidence verified |

A high observed churn rate in a cohort does not automatically mean the corresponding variable is the most important model feature. Correlated variables, interactions, preprocessing and model design can change the ranking.

## 3. Descriptive signals documented in the banking report

These are historical cohort associations, not model importance scores:

| Cohort | Historical churn rate |
|---|---:|
| Inactive customers | 26.85% |
| Active customers | 14.27% |
| 1 product | 27.71% |
| 2 products | 7.58% |
| 3 products | 82.71% |
| 4 products | 100.00% |
| Age 46–55 | 50.57% |
| Germany | 32.44% |
| France | 16.15% |
| Spain | 16.67% |

The 3-product (266 customers) and 4-product (60 customers) cohorts are small relative to the full dataset. Their high rates need uncertainty estimates and careful interpretation. Product identities and actual product usage are not available in the reviewed dataset description.

## 4. Explainability methods and what must be reported

### Random Forest impurity-based importance
- Can summarize how much features reduce node impurity across the fitted forest.
- Is relative to that fitted model and dataset.
- Does not show whether a feature increases or decreases churn risk.
- Can favor variables with many possible split points or categories.
- Can distribute importance across correlated predictors.

### Permutation importance
- Measures the change in a chosen validation metric when one feature is shuffled.
- Should be calculated on held-out data, not the training set alone.
- Correlated features can mask one another's importance; document the scoring metric and repeatability.

### SHAP
- Can explain contributions to model output for individual observations and summarize contributions across a sample.
- Global mean absolute SHAP is a magnitude summary, not a causal effect.
- SHAP direction depends on the explained output/class and the model's probability or raw-score scale.
- Document the background/reference sample, explainer type, output scale, sample size and model version.

No method should be used to imply causation.

## 5. Leakage and governance review

Before publishing explanations, verify:
1. `Exited` is excluded from all model inputs.
2. Customer identifiers and post-outcome or target-proxy fields are excluded.
3. Derived features are available at the intended prediction time and do not encode the exit outcome.
4. Feature selection and preprocessing are fitted within training folds.
5. Importance and SHAP summaries are calculated on a held-out or otherwise clearly defined evaluation sample.
6. Feature names map correctly back to original variables after encoding.
7. Results are stable across resamples or folds; report variability.
8. Sensitive or proxy variables are reviewed for fairness and potential disparate impact.
9. Individual explanations and customer-level predictions remain private.

## 6. Business interpretation guardrails

- Activity status, product count, age band and geography are useful descriptive investigation areas in the supplied historical dataset.
- They are not confirmed top model features until model-specific outputs are reproduced.
- Product count is not product utilization; no product identities, transaction frequency or product-level usage are available.
- Geography and age associations may reflect unmeasured factors and should not be treated as causal.
- Use explanations to support research and human review, not as the sole basis for customer treatment or eligibility decisions.

## 7. Evidence required to close this phase

- Exact feature matrix / feature-name list used by the final churn model.
- Verified model artifact and model version.
- Numerical Random Forest importance table with method clearly identified.
- Held-out permutation-importance results with scoring metric and variability.
- Global SHAP summary (if SHAP was actually run) and selected local explanations.
- Explanation sample size, output scale, class mapping and background data description.
- Stability and leakage checks.
- Fairness review and privacy-safe, aggregated reporting.
- Reproducible code and package versions.

## 8. Audit decision

**Current decision: PARTIALLY COMPLETE.**

The report documents descriptive cohort signals and mentions feature importance as part of the ML research, but it does not provide verifiable banking-model feature ranks or SHAP evidence in the reviewed pages. No feature ranking or SHAP result has been invented. A separate HR analytics report found in the Library was not used as evidence for this banking project.

Do not describe the cohort churn rates as model feature importance, and do not claim the model is explainable or production-ready until the outstanding artifacts are verified.

No customer-level records, identifiers, predictions or secrets are included in this document.

---
*Independent educational analytics. Model explanations describe model behavior, not causal mechanisms or guaranteed future outcomes.*
