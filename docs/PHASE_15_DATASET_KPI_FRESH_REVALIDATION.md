# Phase 15 — Pending Work Closure: Fresh Dataset Validation & KPI Recalculation

**Repository:** rahulvarma137/EUROPEAN-BANK  
**Branch:** main  
**Execution date:** 2026-12-18  
**Scope:** Fresh validation of the supplied original `European_Bank.csv` and recalculation of descriptive KPIs.  
**Status:** THIS WORKSTREAM COMPLETE; OTHER PHASE 15 WORKSTREAMS REMAIN OPEN.

## 1. Execution evidence

The original source CSV was retrieved from the user's project files and processed directly with pandas. The raw customer-level file is not committed to GitHub. The reusable validator is committed as `scripts/validate_dataset.py`; its synthetic-fixture tests are in `tests/test_validate_dataset.py`.

## 2. Fresh structural validation

| Check | Observed | Result |
|---|---:|---|
| Rows | 10,000 | PASS |
| Columns | 14 | PASS |
| Missing cells | 0 | PASS |
| Duplicate rows | 0 | PASS |
| Duplicate CustomerId values | 0 | PASS |
| Dataset year | 2025 only | PASS |
| Binary fields (HasCrCard, IsActiveMember, Exited) | 0/1 only | PASS |
| Required original column set and order | Exact | PASS |

## 3. Fresh KPI recalculation

### Overall and activity

| Metric | Fresh result |
|---|---:|
| Customers | 10,000 |
| Exits | 2,037 |
| Not exited | 7,963 |
| Historical churn | 20.37% |
| Active customers | 5,151 |
| Active exits / churn | 735 / 14.2691% |
| Inactive customers | 4,849 |
| Inactive exits / churn | 1,302 / 26.8509% |
| Inactive minus active gap | 12.5818 percentage points |
| Inactive-to-active churn-rate ratio | 1.8818x |

### Geography

| Geography | Customers | Exits | Churn |
|---|---:|---:|---:|
| France | 5,014 | 810 | 16.1548% |
| Germany | 2,509 | 814 | 32.4432% |
| Spain | 2,477 | 413 | 16.6734% |

### Product count

| Products | Customers | Exits | Churn |
|---|---:|---:|---:|
| 1 | 5,084 | 1,409 | 27.7144% |
| 2 | 4,590 | 348 | 7.5817% |
| 3 | 266 | 220 | 82.7068% |
| 4 | 60 | 60 | 100.0000% |

Average products per customer: **1.5302**.

### Age groups

| Age group | Customers | Exits | Churn |
|---|---:|---:|---:|
| 18–25 | 611 | 46 | 7.5286% |
| 26–35 | 3,542 | 301 | 8.4980% |
| 36–45 | 3,736 | 733 | 19.6199% |
| 46–55 | 1,311 | 663 | 50.5721% |
| 56–65 | 536 | 259 | 48.3209% |
| 66+ | 264 | 35 | 13.2576% |

### Gender and card ownership

| Group | Customers | Exits | Churn |
|---|---:|---:|---:|
| Female | 4,543 | 1,139 | 25.0715% |
| Male | 5,457 | 898 | 16.4559% |
| Has card | 7,055 | 1,424 | 20.1843% |
| No card | 2,945 | 613 | 20.8149% |

### High-balance / inactivity

- 75th percentile Balance threshold: **127,644.24**.
- Customers at or above threshold: **2,500**.
- Inactive in this group: **1,247 (49.88%)**.
- Exits among inactive high-balance customers: **380**.
- Churn among inactive high-balance customers: **30.4731%**.

Other fresh values: median Balance **97,198.54**; median EstimatedSalary **100,193.915**.

## 4. Automated test results

The reusable validation module was tested against synthetic fixtures:

- Valid 10,000-row fixture: PASS.
- Duplicate CustomerId detection: PASS.
- Missing-cell detection: PASS.

**Result: 3 tests passed.** These tests validate the validator's behavior; they are not model tests or a full application test suite.

## 5. Reconciliation and interpretation

Fresh values agree with the previously recorded headline project metrics, including the 10,000 × 14 source structure, zero missing cells, zero duplicate rows/IDs, 20.37% overall churn, activity-group rates, geography rates, product-count rates and high-balance inactivity metrics.

Small 3-product and 4-product cohorts should be interpreted cautiously. These observed group differences are descriptive and do not establish causality or future customer behavior.

## 6. Remaining Phase 15 work — not marked complete

1. **Master dataset row-level audit:** the 10,000 × 19 master CSV was not present among the retrieved files in this execution. Revalidate all five derived fields against the master, including CustomerValueSegment and RSI_Segment thresholds.
2. **Dashboard verification:** the current `EUROPEAN-BANK` repository tree contains only the initial scaffold and documentation placeholders; it does not yet contain an executable Streamlit app, page modules or UI tests.
3. **ML reproduction:** no banking model training script, serialized model or prediction output was found in the repository tree reviewed. Historical metrics remain un-reproduced.
4. **Explainability and fairness:** no banking model feature-importance/SHAP artifact or subgroup prediction outputs were verified.
5. **Deployment readiness:** no executable app/model release, automated CI run, monitoring or rollback test was verified.

## 7. Decision

**Dataset source validation and descriptive KPI recalculation: COMPLETE for the retrieved original CSV.**

**Phase 15 overall: NOT COMPLETE.** Do not mark the entire phase complete until the master dataset, dashboard, model, fairness/explainability and release evidence gaps above are resolved.

Privacy: only aggregate statistics and generic validation code are published. Customer names, IDs and row-level records are not included.
