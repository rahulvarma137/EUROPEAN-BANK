# Phase 15 — Master Dataset Feature Revalidation

## Scope
Reconstructed the five expected derived fields from the original 10,000-row source CSV. Customer-level data and identifiers are not included in this repository.

## Methods and results
- FinancialValueScore = 0.50 × average percentile rank(Balance) + 0.30 × average percentile rank(EstimatedSalary) + 0.20 × average percentile rank(CreditScore). Rank ties use average rank.
- CustomerValueSegment: four equal-frequency quartiles using pandas qcut. Reconstructed counts: Low 2,500; Moderate 2,500; High 2,500; Premium 2,500.
- RSI = 60 × IsActiveMember + 10 × NumOfProducts. Formula matched on all 10,000 rows; range 10–100; mean 46.208.
- EngagementScore = 50 × IsActiveMember + 10 × min(NumOfProducts, 3) + 2 × Tenure. Formula matched on all 10,000 rows; range 10–100; mean 51.0226.
- RSI_Segment was not recreated because the historical cut-points are unavailable.

## Automated tests
Three synthetic-fixture tests passed: expected feature calculations, missing-input rejection, and explicit non-claim of RSI segment validation.

## Limitations and status
This is a transparent reconstruction, not an exact row-level comparison against the historical master_dataset.csv. The original 10,000 × 19 master file was not available for direct comparison. Historical RSI_Segment thresholds are unverified. Phase 15 remains PARTIAL; do not treat this subtask as full master-dataset sign-off.
