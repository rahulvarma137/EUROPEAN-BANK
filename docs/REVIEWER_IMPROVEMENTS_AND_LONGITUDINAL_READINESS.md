# Reviewer Improvements — Evidence and Implementation Plan

## Scope protection

This update preserves the existing 16 analytical sections, global filters, KPI calculations, Plotly visualizations, downloadable tables, premium dark presentation, privacy boundary and no-login viewer experience. Changes are additive and primarily improve interpretation, statistical reproducibility and readiness for future data.

## 1. Product ownership versus actual utilization

The available 2025 source supports:
- NumOfProducts: recorded product count / product-depth proxy.
- HasCrCard: binary credit-card ownership flag.

It does not support actual utilization. Product identities, product-level transaction counts, spend, transaction recency, active-use days and channel activity are absent. Dashboard labels and interpretation now explicitly say that the analysis is product ownership / recorded depth, not transaction utilization or card usage.

Suggested future source grain: one row per pseudonymous customer, product and reporting period, with product type, ownership effective dates, transaction count, spend/value, last-used date and active-use days. Do not add customer names, account numbers or direct identifiers to this public repository.

## 2. FinancialValueScore guardrail

The current score remains:
0.50 × percentile_rank(Balance)
+ 0.30 × percentile_rank(EstimatedSalary)
+ 0.20 × percentile_rank(CreditScore)

This is an exploratory relative ranking within the loaded sample. It is not profitability, revenue, margin, assets under management, customer lifetime value or a validated prediction of future contribution. A genuine profitability / CLV analysis would require revenue and fee streams, funding and servicing costs, customer cash flows and a defined lifetime horizon.

## 3. Statistical evidence

The statistical revalidation script now:
- derives active/inactive cohort sizes and exits from the supplied data rather than hard-coded 2025 counts;
- reports Wilson 95% confidence intervals for every subgroup churn rate;
- reports Newcombe 95% confidence intervals for each subgroup-versus-rest difference;
- applies Benjamini-Hochberg false-discovery-rate adjustment across one-versus-rest subgroup tests;
- reports chi-square association tests and Cramer's V effect sizes;
- validates binary outcomes, missing values, cohort availability and p-value inputs.

Run:
python scripts/statistical_revalidation.py path/to/approved_dataset.csv --output reports/generated/phase_15_5_statistical_results.json

Interpretation remains observational. Statistical significance and confidence intervals do not establish causation or remove confounding.

## 4. Multi-period retention and lifecycle analysis

The current published cohort is a single 2025 snapshot and the public version intentionally removes CustomerId. It therefore cannot support customer-level repeat-period retention, lifecycle transitions or year-over-year trends. No synthetic 2024 or 2026 data is created.

A tested helper is added at src/longitudinal_analysis.py. It requires:
- a stable pseudonymous CustomerId (or equivalent key);
- a parseable ReportingPeriod date;
- a binary period-level Exited field;
- at least two distinct reporting periods;
- no duplicate customer-period rows.

It returns aggregate period churn/retention and adjacent-period repeat-customer retention summaries only. Customer identifiers are not returned. The helper does not make the current 2025-only dashboard appear longitudinal.

Recommended future cadence: monthly or quarterly snapshots with a stable salted/pseudonymous customer key, documented exit-event semantics, product ownership/activity and (where permitted) service/intervention history.

## Verification boundary

Automated tests are added for data-derived statistical comparisons, confidence intervals, multiple-testing adjustment, and longitudinal input validation. A clean-environment full test run and live Streamlit visual QA remain required before merging or describing the update as production-ready.
