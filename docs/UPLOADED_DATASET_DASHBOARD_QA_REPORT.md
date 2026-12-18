# Uploaded Dataset QA Report — Executive Dashboard

**Repository:** `rahulvarma137/EUROPEAN-BANK`  
**Branch:** `main`  
**Source reviewed:** user-uploaded `European_Bank(2).csv`  
**Review scope:** source validation, aggregate KPI recomputation, and static review of `app.py`  
**Privacy:** no customer-level rows, names, identifiers, or source CSV were added to this repository.

## 1. Source file validation

| Check | Result |
|---|---:|
| Rows | 10,000 |
| Columns | 14 |
| Required source fields | Present |
| Missing cells | 0 |
| Duplicate rows | 0 |
| Duplicate CustomerId values | 0 |
| Reporting year | 2025 only |
| HasCrCard values | 0/1 only |
| IsActiveMember values | 0/1 only |
| Exited values | 0/1 only |
| Age range observed | 18–92 |
| Tenure range observed | 0–10 |
| Product count values | 1–4 |
| Balance minimum | 0 |
| EstimatedSalary minimum | 11.58 |

The source has the expected 14-column schema. Customer-level identifiers were not printed in the report.

## 2. Recomputed aggregate results

| Metric | Recomputed result |
|---|---:|
| Exited customers | 2,037 |
| Retained customers | 7,963 |
| Churn rate | 20.37% |
| Retention rate | 79.63% |
| Active customers | 5,151 |
| Inactive customers | 4,849 |
| Active cohort churn | 14.27% |
| Inactive cohort churn | 26.85% |
| Average products per customer | 1.53 |
| Average tenure | 5.01 |
| Average RSI (documented formula) | 46.21 |
| Balance 75th percentile | 127,644.24 |
| High-balance customers | 2,500 |
| High-balance inactive customers | 1,247 |
| High-balance disengagement rate | 49.88% |
| Churn among high-balance inactive customers | 30.47% |
| Card ownership penetration | 70.55% |

### Country churn

| Country | Customers | Churn |
|---|---:|---:|
| France | 5,014 | 16.15% |
| Germany | 2,509 | 32.44% |
| Spain | 2,477 | 16.67% |

### Other cohort checks

- Female churn: 25.07%; Male churn: 16.46%.
- Product-count churn: 1 product 27.71%; 2 products 7.58%; 3 products 82.71%; 4 products 100%.
- Value-score quartiles: 2,500 customers in each of Low, Moderate, High, Premium.
- Card ownership cohort churn: no card 20.81%; card owner 20.18%. This is ownership, not card usage.

The recomputed values match the previously documented aggregate figures for these metrics.

## 3. Dashboard review

The current `app.py` contains all 16 named sections and a global Geography filter. It keeps CustomerId and Surname out of displayed tables and does not write uploaded data to disk.

A validation weakness was found: the app displayed quality checks but could continue rendering when checks failed, and numeric coercion could silently introduce missing values. This was corrected in commit:

`d109b21e13f08244951c393e88087154f66ed447`

The updated `prepare()` now stops analysis when the source contains missing cells, duplicate rows, duplicate customer IDs, a non-2025 year, invalid binary values, or non-numeric/non-finite numeric values. The updated file was fetched from GitHub and the inserted checks were verified.

## 4. KPI operational definitions and recomputed results

The supplied project document names each KPI and describes its purpose, but it does not specify a complete mathematical formula for every KPI. To make the dashboard measurable without misrepresenting the source document, the following explicit operational definitions are used in the dashboard. These are implementation definitions, not verbatim formulas supplied by the project document.

| Required KPI | Dashboard operational definition | Full-dataset result |
|---|---|---:|
| Engagement Retention Ratio | Active-customer retention rate ÷ inactive-customer retention rate | 1.172 |
| Product Depth Index | Mean product count among retained customers ÷ mean product count among exited customers | 1.047 |
| High-Balance Disengagement Rate | Inactive customers in the upper balance quartile ÷ all customers in the upper balance quartile | 49.88% |
| Credit Card Stickiness Score | Card-owner retention rate minus non-owner retention rate, in percentage points | +0.63 pp |
| Relationship Strength Index | 60 × IsActiveMember + 10 × NumOfProducts; report the population mean | 46.21 |

Supporting values:
- Active retention: 85.73%; inactive retention: 73.15%.
- Mean products among retained customers: 1.5443; among exited customers: 1.4752.
- Card-owner retention: 79.82%; non-owner retention: 79.19%.
- RSI is a transparent proxy, not a validated retention probability. Historical RSI segment thresholds remain unavailable.
- Product Depth Index is a population-level ratio and should be read alongside the product-count cohort churn table: the 3- and 4-product cohorts are small and have high observed churn. The ratio does not establish that adding products causes retention.
- Card ownership is not card usage; the source has no card transaction history.

## 5. Project requirement implementation update

The dashboard now includes the four named core modules:
1. Engagement vs churn overview.
2. Product utilization impact analysis.
3. High-value disengaged customer detector.
4. Retention strength scoring panels.

It also includes the specified user controls:
- Engagement profile filter.
- Product count range slider.
- Minimum balance threshold slider.
- Minimum estimated salary threshold slider.
- Geography filter retained as an additional segmentation control.

The code was committed as `8b7839f4a9be2bac7fd2957ba4978c29ee754b51` and fetched back from GitHub to verify the module and filter labels.

## 6. QA limitations and next work

- This was a data-level recomputation and static source review, not a live Streamlit browser session.
- Streamlit is not installed in the current analysis runtime, so interactive desktop/mobile rendering and app startup were not executed.
- The dashboard's 16 sections exist, but some sections use generic distribution charts and generic cohort outputs. A point-by-point visual and analytical acceptance review remains open.
- Historical RSI segment thresholds are not available in the repository search results.
- The five named KPI definitions should be taken from the original approved project instructions before implementing any missing formula.
- No ML model, deployment, or production approval is claimed by this QA report.

## 7. Reusable KPI module and automated test setup

A reusable implementation was added at `src/project_kpis.py`. The four KPI ratio/impact calculations and RSI mean are now called by the dashboard's core module panels rather than being separately re-implemented in those panels.

Unit tests were added at `tests/test_project_kpis.py` for:
- presence of the five KPI outputs and expected high-balance cohort calculation on a synthetic fixture;
- rejection of missing required columns;
- rejection of missing values;
- rejection of invalid binary values;
- rejection of an empty input.

A GitHub Actions workflow was added at `.github/workflows/kpi-tests.yml` to run those tests on relevant pushes and pull requests. The workflow file was fetched back and verified. At the time of this report update, no workflow run was returned for the workflow-creation commit, so **automated test execution is pending and is not claimed as passed**.

## 8. Filter-consistency acceptance review

A source-level acceptance review identified a threshold-consistency issue: high-balance and upper-quartile customer-value thresholds could shift when dashboard filters changed. This would make cohort comparisons across filter selections inconsistent.

The implementation has been corrected:
- The high-balance Q75 threshold is now calculated from the full loaded dataset and passed as the reference population to the reusable KPI module. The selected dashboard view is then assessed against that fixed threshold.
- The upper-quartile FinancialValueScore threshold is now anchored to the full loaded dataset, rather than recalculated within the filtered view.
- The High-Balance Disengagement KPI is displayed in the High-Value Disengaged Detector module with its fixed threshold and filtered cohort count.
- A regression unit test was added to verify that a filtered subset retains the full-population balance threshold.

Relevant commits:
- KPI threshold fix: `70c3420`
- Dashboard threshold consistency: `dc9bd43`
- Regression test: `d08b49a`

The changed files were fetched back from GitHub and checked for the expected code. GitHub Actions has not yet returned a workflow run for the test commit, so execution remains pending. No browser-level or responsive visual test is claimed.

## 9. Dashboard requirement acceptance checks

A source-level acceptance test suite was added at `tests/test_dashboard_acceptance.py`. It checks:
- presence of all four required core modules;
- the ordered sequence of analytical sections 1 through 16;
- Geography, engagement-profile, product-count, balance and salary controls;
- dataset validation and privacy safeguards;
- stable full-population balance/value thresholds under filters;
- dashboard references to all five project KPI outputs;
- absence of a login/authentication requirement.

The GitHub Actions workflow now runs both the KPI unit tests and dashboard acceptance tests on relevant pushes and pull requests. The workflow and test files were fetched back from the repository and verified. No workflow run was returned for the latest workflow commit when checked; therefore these tests are **configured, not yet confirmed executed or passed**.

A source review also caught and corrected malformed escaped line breaks in the High-Value Disengaged Detector block before the acceptance-test commit. The corrected lines were fetched back from GitHub and verified.

## 10. CI failure diagnosis and correction

The first combined KPI + dashboard acceptance run (`5753931`) failed during test collection, before any test executed. GitHub Actions logs identified a Python `SyntaxError` in the multiline function signature in `src/project_kpis.py`: escaped newline characters had been committed literally.

The signature was corrected to use real source-code line breaks in commit `906f026`. The corrected module was fetched back from GitHub and its opening lines verified. A new workflow run for this correction commit was not yet returned at the time of this report update, so the fix is committed but the rerun is not yet confirmed green.

## 7. Conclusion

The uploaded 2025 source passed the inspected structural and quality checks. Core churn, retention, geography, activity, product-count, high-balance and RSI aggregate calculations were independently recomputed and matched the recorded values. The dashboard's source validation was hardened. The project is **not yet fully QA-approved**: the KPI operational definitions are now documented and automated tests are configured, but test execution, Streamlit runtime startup, and live visual testing remain open.

## 11. CI verification update — 18 December 2026

The earlier statements in Sections 7–10 that automated execution was pending are historical notes from the time those sections were written. The following subsequent GitHub Actions runs completed successfully on the `main` branch:

| Run | Commit | Result | Verified checks |
|---|---|---|---|
| [Run #8](https://github.com/rahulvarma137/EUROPEAN-BANK/actions/runs/50348653934) | `1bdb04a0afcbc393bd9b2e0b3ee782925ca28310` | Success | Python compile check; KPI and dashboard acceptance tests |
| [Run #9](https://github.com/rahulvarma137/EUROPEAN-BANK/actions/runs/50348785044) | `396ce551c031ec5a762313685ae79a9ce2cfb371` | Success | Dependency installation; Python compile check; Streamlit AppTest startup without private data; KPI and dashboard acceptance tests |

Run #9's job-step results were checked: every step completed successfully, including **Smoke-test Streamlit app without private dataset** and **Run project KPI unit tests**.

### Updated verification boundary

- Automated CI, source compilation, data-free Streamlit startup, KPI unit tests, and source-level dashboard acceptance tests: **PASS**.
- Execution against the uploaded 10,000-row private dataset in an interactive browser session: **not covered by CI**.
- Desktop, tablet and mobile visual review: **not covered by CI**.
- Live hosting/deployment availability: **not verified by these workflow runs**.

Therefore, the project has a green automated CI baseline, but the dashboard must not yet be described as fully browser-QA-approved or deployment-verified.
