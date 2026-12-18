# Phase 15.3 — Data Cleaning & Feature Engineering Audit

**Project:** European Bank — Customer Engagement & Product Utilization Analytics for Retention Strategy  
**Repository:** rahulvarma137/EUROPEAN-BANK  
**Status:** PARTIALLY COMPLETE — feature definitions and historical validation evidence reviewed; transformation-log and fresh row-level verification remain open.  
**Evidence:** Phase 11 Data Validation Report and project research documentation located in the project file library.

## 1. Audit scope

This audit reviews (a) the documented condition of the source and analytical master, (b) preservation of original source fields, and (c) definitions and known validation evidence for five derived features.

It does not claim that the cleaning pipeline has been rerun. The actual source and master CSV files, executable preprocessing code, and a complete transformation log were not available in the evidence reviewed for this repository update.

## 2. Data cleaning audit

| Control | Historical evidence | Audit conclusion |
|---|---|---|
| Missing values | 0 in original and master | Previously reported PASS; fresh rerun pending |
| Duplicate rows | 0 in original and master | Previously reported PASS; fresh rerun pending |
| Duplicate CustomerId | 0 in original and master | Previously reported PASS; fresh rerun pending |
| Original columns | 14/14 preserved | Previously reported PASS |
| Original-to-master values | Exact match | Previously reported PASS |
| Source year | 2025 only | Previously reported PASS |
| Binary fields | Reported as valid 0/1 | Previously reported PASS; exact field list/value scan should be rerun |

### Cleaning decisions that must be documented

The evidence confirms clean structural checks but does not provide a reproducible log of every cleaning operation. Before sign-off, record explicitly:

1. Whether any rows were removed; if none, record zero removed.
2. Whether any columns were removed; if none, record zero removed.
3. Whether missing values were imputed; if none, record no imputation.
4. Whether duplicates were removed; if none, record no duplicate removal.
5. Whether data types were converted and which columns were affected.
6. Whether outliers were capped, winsorized, transformed, or retained.
7. Whether category labels were standardized and the exact mapping, if any.
8. Whether scaling or encoding was applied, and whether it was fit only on training data for predictive modelling.

**Important:** Do not claim outlier treatment, normalization, encoding, imputation, or row deletion unless supported by code and a before/after audit. A value being statistically unusual does not automatically make it erroneous.

## 3. Feature engineering audit

The project records five derived fields:

| Derived field | Documented definition | Historical validation evidence |
|---|---|---|
| FinancialValueScore | 0.50 × percentile-rank(Balance) + 0.30 × percentile-rank(EstimatedSalary) + 0.20 × percentile-rank(CreditScore) | 10,000/10,000 exact matches reported |
| CustomerValueSegment | Quartile-based grouping of FinancialValueScore | Four groups of 2,500 each reported |
| RSI | 60 × IsActiveMember + 10 × NumOfProducts | 10,000/10,000 exact matches reported |
| RSI_Segment | Categorical bands: Very Weak, Weak, Moderate, Strong | Category counts reproduced from master; threshold boundaries not present in evidence reviewed |
| EngagementScore | 50 × IsActiveMember + 10 × min(NumOfProducts, 3) + 2 × Tenure | 10,000/10,000 exact matches reported |

### 3.1 FinancialValueScore

- Uses relative percentile ranks of Balance, EstimatedSalary and CreditScore.
- Weights sum to 100%.
- It is a project-defined relative score, not bank profitability, assets under management, or customer lifetime value.
- Revalidation should confirm percentile-rank method, tie handling, rank scale, null handling and rounding.

### 3.2 CustomerValueSegment

Reported distribution:

| Segment | Customers |
|---|---:|
| Low Value | 2,500 |
| Moderate Value | 2,500 |
| High Value | 2,500 |
| Premium Value | 2,500 |

- The equal-sized distribution is consistent with a quartile-based approach.
- The exact cut points, interval inclusivity, tie handling and label-to-quartile mapping must be retained in code/documentation.
- Do not assume that the segment names imply actual customer profitability.

### 3.3 RSI

Definition: RSI = 60 × IsActiveMember + 10 × NumOfProducts

- This formula combines activity status and number of products.
- It is a deterministic project-defined index, not an externally validated banking standard.
- Confirm allowed input ranges and the resulting score range against the actual dataset.

### 3.4 RSI_Segment

Reported counts:

| Segment | Customers |
|---|---:|
| Very Weak | 4,818 |
| Weak | 31 |
| Moderate | 2,563 |
| Strong | 2,588 |

- Counts sum to 10,000.
- The exact numerical thresholds and boundary rules were not present in the evidence reviewed.
- Therefore, category counts alone are insufficient to independently verify the segmentation logic. Preserve and test the actual threshold mapping.

### 3.5 EngagementScore

Definition: 50 × IsActiveMember + 10 × min(NumOfProducts, 3) + 2 × Tenure

- Product count is capped at 3 for this score.
- This score overlaps mathematically with IsActiveMember and NumOfProducts.
- Avoid using EngagementScore together with its component variables in the same predictive model without a deliberate redundancy/feature-leakage assessment.
- It is exploratory and not externally validated.

## 4. Leakage, consistency and modelling safeguards

1. For predictive modelling, calculate percentile ranks, medians, quartile cutoffs, imputation values and scaling parameters from training data only, then apply them to validation/test data.
2. Keep target Exited out of any feature calculation intended for pre-exit prediction.
3. Do not use post-exit information or any feature that would only become known after the prediction point.
4. Document whether derived segments are descriptive outputs or model inputs; do not treat them as independently predictive evidence when they are built from the same source features.
5. Evaluate correlated/redundant features before model fitting.

## 5. Required evidence to close Phase 15.3

- Source-to-master transformation script or notebook.
- Before/after row and column counts for each cleaning step.
- Explicit outlier policy and evidence of any treatment.
- Data-type and category normalization mapping.
- Exact percentile-rank implementation and quartile cut points.
- Exact RSI_Segment threshold boundaries.
- Row-level recomputation of all five features with mismatch counts.
- Train/test-safe fitting of any preprocessing used in predictive models.
- A reproducible run log and code/version reference.

## 6. Audit decision

**Current decision: PARTIALLY COMPLETE.**

Feature definitions and previously recorded formula evidence for FinancialValueScore, RSI and EngagementScore have been documented. CustomerValueSegment has a reported balanced distribution; RSI_Segment counts are known, but its numerical thresholds are not. The cleaning transformation log and fresh raw-file recomputation remain outstanding.

No raw customer-level data is included in this public repository audit document.

---
*Independent educational analytics project. These indicators are project-defined and must not be represented as official bank measures or validated decision scores.*
