# Phase 15.2 — Dataset & Data Quality Final Verification

**Project:** European Bank — Customer Engagement & Product Utilization Analytics for Retention Strategy  
**Repository:** rahulvarma137/EUROPEAN-BANK  
**Audit status:** PARTIALLY COMPLETE — historical validation evidence reviewed; fresh raw-file recomputation is pending.  
**Evidence reviewed:** `European_Bank_Phase_11_Data_Validation_Report.xlsx` (Phase 11 report dated 18 Dec 2026).

## 1. Dataset specification

| Dataset | Reported dimensions | Description |
|---|---:|---|
| Original source | 10,000 rows × 14 columns | Supplied 2025 customer-level source data |
| Analytical master | 10,000 rows × 19 columns | Original fields plus five project-derived indicators |

Original fields reported: Year, CustomerId, Surname, CreditScore, Geography, Gender, Age, Tenure, Balance, NumOfProducts, HasCrCard, IsActiveMember, EstimatedSalary, Exited.

Derived fields reported: FinancialValueScore, CustomerValueSegment, RSI, RSI_Segment, EngagementScore.

## 2. Previously recorded Phase 11 validation results

The Phase 11 workbook records the following outcomes:

| Validation check | Recorded result | Status |
|---|---:|---|
| Original dataset row count | 10,000 (expected 10,000) | PASS |
| Original dataset column count | 14 (expected 14) | PASS |
| Master dataset row count | 10,000 (expected 10,000) | PASS |
| Master dataset column count | 19 (expected 19) | PASS |
| Original missing cells | 0 | PASS |
| Master missing cells | 0 | PASS |
| Original duplicate rows | 0 | PASS |
| Master duplicate rows | 0 | PASS |
| Original duplicate CustomerIds | 0 | PASS |
| Master duplicate CustomerIds | 0 | PASS |
| Unique source year | 2025 | PASS |
| Binary fields | Reported valid as 0/1 | PASS |
| Original columns preserved in master | 14 of 14 | PASS |
| Derived columns present | 5 of 5 | PASS |
| Original-to-master source values | Exact match | PASS |
| FinancialValueScore formula check | 10,000 / 10,000 exact matches | PASS |
| RSI formula check | 10,000 / 10,000 exact matches | PASS |
| EngagementScore formula check | 10,000 / 10,000 exact matches | PASS |

**Evidence limitation:** These are results transcribed from the prior Phase 11 validation workbook. The raw CSV and master CSV have not been reloaded and recomputed as part of this Phase 15.2 repository audit. Therefore this document does not claim a fresh independent rerun.

## 3. Data quality interpretation

- The previously recorded structural checks indicate consistent row/column counts, zero missing cells, zero duplicate rows, and unique customer identifiers.
- The source-to-master comparison was reported as an exact match for the 14 original fields.
- The Phase 11 workbook explicitly records formula checks for FinancialValueScore, RSI, and EngagementScore.
- Presence of all five derived columns was checked, but the evidence reviewed here does not show row-by-row formula verification for CustomerValueSegment and RSI_Segment. Those two assignments must be explicitly revalidated.
- The binary-field check should be rerun against the actual files to record the exact fields tested and their observed unique values.

## 4. Required fresh verification before sign-off

The following tasks remain open until the original and master files are available to the audit process:

1. Reload both source files from the approved local/private data location.
2. Recalculate shape, column names, data types, null counts, duplicate rows and duplicate CustomerIds.
3. Verify allowed values and ranges for Year, CreditScore, Age, Tenure, Balance, NumOfProducts, HasCrCard, IsActiveMember and Exited.
4. Compare all 14 original fields row-by-row between source and master, using CustomerId alignment and explicit mismatch counts.
5. Recompute FinancialValueScore, CustomerValueSegment, RSI, RSI_Segment and EngagementScore using the approved project definitions; report exact match counts and tolerances.
6. Check category labels, unexpected whitespace, invalid categories and impossible numeric values.
7. Record a reproducible audit date, code version, input file hashes and output summary.
8. Have a second review of the final results before Phase 15.2 is marked complete.

## 5. Privacy and repository controls

This repository is public. Do not commit raw customer-level files, names, CustomerIds, account information, row-level predictions, or other identifiable records. Keep source and master datasets in an approved private/local storage location. Only publish aggregated, disclosure-reviewed quality results and non-sensitive audit code.

## 6. Phase 15.2 decision

**Current decision: PARTIALLY COMPLETE.**

Historical Phase 11 evidence has been located and documented. Final PASS/sign-off is withheld until the raw original and master datasets are freshly revalidated and the two remaining derived segment fields are explicitly checked.

---
*This is an independent educational analytics project. The dataset and derived indicators should not be represented as an official bank audit or externally validated banking measures.*
