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

## 4. KPI coverage still requiring specification

The dashboard currently calculates or displays related measures, but the repository search did not locate authoritative formulas for all five named project KPIs. No formula has been invented.

| Required KPI | Current dashboard status |
|---|---|
| Engagement Retention Ratio | Related retention and activity cohort rates are shown; exact named KPI formula is not established |
| Product Depth Index | Mean product count is calculated (1.53); named KPI definition is not established |
| High-Balance Disengagement Rate | Calculated as high-balance inactive / all high-balance customers; 49.88% |
| Credit Card Stickiness Score | Card ownership and churn cohorts are shown; stickiness formula is not established |
| Relationship Strength Index | RSI is calculated as 60 × IsActiveMember + 10 × NumOfProducts; historical segment thresholds remain unavailable |

## 5. QA limitations and next work

- This was a data-level recomputation and static source review, not a live Streamlit browser session.
- Streamlit is not installed in the current analysis runtime, so interactive desktop/mobile rendering and app startup were not executed.
- The dashboard's 16 sections exist, but some sections use generic distribution charts and generic cohort outputs. A point-by-point visual and analytical acceptance review remains open.
- Historical RSI segment thresholds are not available in the repository search results.
- The five named KPI definitions should be taken from the original approved project instructions before implementing any missing formula.
- No ML model, deployment, or production approval is claimed by this QA report.

## 6. Conclusion

The uploaded 2025 source passed the inspected structural and quality checks. Core churn, retention, geography, activity, product-count, high-balance and RSI aggregate calculations were independently recomputed and matched the recorded values. The dashboard's source validation was hardened. The project is **not yet fully QA-approved**: exact KPI specifications and live visual/runtime testing remain open.
