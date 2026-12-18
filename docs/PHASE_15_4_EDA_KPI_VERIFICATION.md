# Phase 15.4 — EDA & KPI Calculation Verification

**Project:** European Bank — Customer Engagement & Product Utilization Analytics for Retention Strategy  
**Repository:** rahulvarma137/EUROPEAN-BANK  
**Status:** PARTIALLY COMPLETE — historical report and presentation values reconciled at summary level; fresh dataset recomputation and dashboard-to-source comparison remain pending.  
**Evidence reviewed:** European_Bank_Final_Research_Report.pdf, European_Bank_Final_Presentation.pptx, and related project research outputs in the file library.

## 1. KPI definitions

- Historical churn rate = records with Exited = 1 / all records in the cohort × 100.
- Retained share = records with Exited = 0 / all records × 100.
- Cohort churn rate = cohort records with Exited = 1 / all records in that cohort × 100.
- Percentage-point gap = rate A − rate B, expressed in percentage points.
- Churn-rate ratio = rate A / rate B.
- High-balance disengagement = inactive customers in the top Balance quartile / all customers in the top Balance quartile × 100.
- Product depth index = mean NumOfProducts across the dataset.

## 2. Overall retention KPIs

| KPI | Reported value | Calculation basis |
|---|---:|---|
| Total customers | 10,000 | Dataset row count |
| Historical exits | 2,037 | Exited = 1 |
| Historical churn | 20.37% | 2,037 / 10,000 |
| Retained / not exited | 7,963 | Exited = 0 |
| Retained share | 79.63% | 7,963 / 10,000 |

**Arithmetic check:** 2,037 + 7,963 = 10,000 and 20.37% + 79.63% = 100.00%.

## 3. Activity cohort KPIs

| Activity cohort | Customers | Exited | Churn rate |
|---|---:|---:|---:|
| Active | 5,151 | 735 | 14.27% |
| Inactive | 4,849 | 1,302 | 26.85% |
| Total | 10,000 | 2,037 | 20.37% |

- Inactive minus active churn gap: 26.8509% − 14.2691% = 12.5818 percentage points (reported as 12.58 pp).
- Inactive-to-active churn-rate ratio: 26.8509% / 14.2691% = approximately 1.8818×.
- Cohort totals reconcile: 5,151 + 4,849 = 10,000; 735 + 1,302 = 2,037.

Interpretation: inactivity is associated with higher historical churn in this dataset; this does not establish causation.

## 4. Geography KPIs

| Geography | Customers | Reported churn |
|---|---:|---:|
| France | 5,014 | 16.15% |
| Germany | 2,509 | 32.44% |
| Spain | 2,477 | 16.67% |
| Total | 10,000 | — |

The three reported country counts sum to 10,000. Germany has the highest reported historical churn rate among these groups. The country-level exit numerators were not present in the evidence excerpt reviewed and should be included in a fresh KPI export.

## 5. Product-count KPIs

| Products held | Customers | Exited | Churn rate |
|---:|---:|---:|---:|
| 1 | 5,084 | 1,409 | 27.71% |
| 2 | 4,590 | 348 | 7.58% |
| 3 | 266 | 220 | 82.71% |
| 4 | 60 | 60 | 100.00% |
| Total | 10,000 | 2,037 | 20.37% |

- Product-count cohort sizes sum to 10,000.
- Exit counts sum to 2,037.
- Mean products held: 1.5302 per customer (reported).
- The 3- and 4-product cohorts are comparatively small; their rates should be interpreted with sample-size context.
- Product count is not evidence of actual product usage because product identities, combinations and transaction activity are absent.

## 6. Demographic KPIs

### Age groups

| Age group | Customers | Reported churn |
|---|---:|---:|
| 18–25 | 611 | 7.53% |
| 26–35 | 3,542 | 8.50% |
| 36–45 | 3,736 | 19.62% |
| 46–55 | 1,311 | 50.57% |
| 56–65 | 536 | 48.32% |
| 66+ | 264 | 13.26% |
| Total | 10,000 | — |

The age-group counts sum to 10,000. The highest reported rate is in the 46–55 cohort. Cohort size and descriptive—not causal—interpretation must accompany this finding.

### Gender

- Female churn: 25.07% (reported).
- Male churn: 16.46% (reported).
- Gender cohort counts and exit numerators were not included in the evidence excerpt reviewed; retrieve them from a fresh grouped calculation before final sign-off.

## 7. Balance, salary and card KPIs

| Measure | Reported result |
|---|---:|
| 75th percentile Balance threshold | 127,644.24 |
| Customers in top balance quartile | 2,500 |
| Inactive in top balance quartile | 1,247 |
| High-balance disengagement | 49.88% |
| Exited among inactive high-balance customers | 380 / 1,247 |
| Churn in inactive high-balance cohort | 30.4731% |
| Median Balance | 97,198.54 |
| Median EstimatedSalary | 100,193.91 |
| Card holders | 7,055 |
| Cardholder exits | 1,424 |
| Cardholder churn | 20.1843% |
| Non-cardholders | 2,945 |
| Non-cardholder exits | 613 |
| Non-cardholder churn | 20.8149% |

Card ownership is not card usage or stickiness. Balance/salary quadrants are relative sample groups and do not establish financial distress, affordability or causation.

## 8. Cross-output consistency review

The research report and final presentation both show the same principal headline figures in the evidence reviewed: 10,000 records; 2,037 exits; 20.37% churn; 79.63% retained; active/inactive cohort counts and rates; top-balance disengagement of 49.88%; product-count cohort counts/rates; and country-level churn rates.

This is a summary-level comparison of the available report and presentation text. The Streamlit dashboard source and its live rendered outputs were not inspected in this audit, and no fresh groupby calculations were run against the raw CSV. Therefore full dashboard/Excel/report reconciliation is still open.

## 9. Outstanding verification tasks

1. Recalculate every KPI from the approved master dataset using a reproducible script.
2. Export cohort numerators, denominators, rates and rounding rules for every dashboard chart.
3. Include country and gender exit counts, not rates alone.
4. Confirm age-band boundaries and treatment of boundary ages.
5. Confirm quantile interpolation/tie handling for the top-balance quartile.
6. Compare the generated KPI table with the Excel workbook, research report, presentation and Streamlit dashboard.
7. Add automated assertions for totals, mutually exclusive cohorts, and numerator/denominator consistency.
8. Capture dashboard screenshots or test outputs and record the exact code commit used.

## 10. Audit decision

**Current decision: PARTIALLY COMPLETE.**

Historical KPI values and major cohort totals were documented and checked for summary-level arithmetic consistency. The report and presentation appear aligned on the headline metrics reviewed. Final PASS is withheld until a reproducible calculation is run against the actual dataset and the dashboard/Excel outputs are compared directly.

No customer-level data is included in this public repository document.

---
*Independent educational, retrospective descriptive analysis. Historical cohort differences do not prove causation and should not be represented as future churn forecasts.*
