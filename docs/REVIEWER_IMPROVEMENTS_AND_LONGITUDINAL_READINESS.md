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

This is an exploratory relative ranking within the loaded sample. Percentile ranks are recalculated on the full loaded reference population, so a customer’s score can change when that population changes; ties can also reduce the number of distinct quartile bands. It is not profitability, revenue, margin, assets under management, customer lifetime value or a validated prediction of future contribution. A genuine profitability / CLV analysis would require revenue and fee streams, funding and servicing costs, customer cash flows and a defined lifetime horizon.

## 3. Statistical evidence

The statistical revalidation script now:
- derives active/inactive cohort sizes and exits from the supplied data rather than hard-coded 2025 counts;
- reports Wilson 95% confidence intervals for every subgroup churn rate;
- reports Newcombe 95% confidence intervals for each subgroup-versus-rest difference;
- applies Benjamini-Hochberg false-discovery-rate adjustment across the declared family of one-versus-rest subgroup tests;
- reports uncorrected Pearson chi-square association tests and Cramér's V effect sizes, with minimum expected cell counts flagged;
- uses a two-proportion z-test for adequately populated one-versus-rest comparisons and Fisher's exact test when any expected 2×2 cell is below five;
- validates binary outcome/activity/ownership flags, numeric age and product count, missing values, cohort availability, interval counts and p-value inputs.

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

## Client feedback acceptance checklist (22 Dec 2026)

| Client requirement | Implemented acceptance evidence | Remaining dependency / limitation |
|---|---|---|
| Product ownership vs actual utilisation | Dashboard labels `NumOfProducts` as recorded product count / portfolio depth and `HasCrCard` as card ownership. The dashboard explicitly avoids interpreting either field as activation, transactions, or card spending. | Actual utilisation metrics require genuine transaction or product-usage history with dates and customer-level linkage. |
| Financial Value Score | Formula documented as `0.50 × percentile-rank(Balance) + 0.30 × percentile-rank(EstimatedSalary) + 0.20 × percentile-rank(CreditScore)`. Unit test verifies the engineered score. The score is described as an exploratory relative proxy. | It is not profitability, revenue, margin, AUM, CLV, or a validated prediction. These require verified financial outcomes and validation. |
| Statistical significance and confidence intervals | Statistical revalidation includes group sample sizes, churn rates, Wilson 95% intervals, subgroup-vs-rest Newcombe intervals, two-proportion tests, effect sizes, and Benjamini–Hochberg FDR adjustment. Regenerated JSON stores subgroup comparison fields. | Tests are unadjusted descriptive associations and do not establish causality. Very small cohorts should be interpreted with their sample sizes and intervals. |
| Multiple reporting periods / longitudinal analysis | Multi-Year upload page accepts genuine CSV/XLSX/XLS snapshots, validates dates and duplicate customer-period keys, and reports period summaries and observed repeat-customer retention. It does not treat absence from a later file as confirmed churn. Annual roll-ups pool customer-period observations (exit counts divided by customer-period counts), rather than taking an unweighted mean of period rates; these are labelled weighted period rates, not unique-customer annual churn. | Genuine 2024–2026 client snapshots are needed for real historical trend analysis. Current public dataset remains a 2025 snapshot; no periods are fabricated. |

### Release gate

- [x] Statistical artifact contains subgroup-vs-rest comparison fields and FDR-adjusted p-values.
- [x] FinancialValueScore formula is covered by a unit test.
- [x] CI compiles app, page and tests; smoke-tests the main dashboard and Multi-Year page; runs project unit tests.
- [ ] Validate longitudinal calculations against client-supplied multi-period records.
- [ ] Validate actual product utilisation against client-supplied transaction/usage history.
- [ ] Complete live visual QA on desktop and mobile after the PR is approved for deployment.

**Release status:** reviewer-improvement branch only. PR remains unmerged and the live Streamlit deployment is unchanged until explicit approval.

