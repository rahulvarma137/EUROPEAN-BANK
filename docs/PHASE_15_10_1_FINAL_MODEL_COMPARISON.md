# Phase 15.10 — Point 1: Final Model Comparison

## Execution status
The Phase 15.6 model-comparison pipeline was independently re-executed against the source `European_Bank.csv` in the working environment on 18 Dec 2026.

- Dataset: 10,000 rows; target churn rate 20.37%.
- Split: stratified 80/20, random_state=42; 8,000 train and 2,000 test rows.
- Validation: 3-fold stratified ROC-AUC cross-validation on the training partition.
- Features: CreditScore, Age, Tenure, Balance, NumOfProducts, HasCrCard, IsActiveMember, EstimatedSalary, Geography, Gender.
- Excluded: CustomerId, Surname, Year.
- Preprocessing: median imputation for numeric columns; most-frequent imputation and one-hot encoding for categorical columns; numeric scaling for logistic regression; preprocessing fitted inside each pipeline.

## Holdout model comparison (threshold 0.50)

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 71.35% | **85.85%** |
| Churn precision | 38.72% | **69.62%** |
| Churn recall | **70.02%** | 54.05% |
| Churn F1 | 49.87% | **60.86%** |
| ROC-AUC | 77.72% | **85.72%** |
| Average precision | 46.79% | **68.03%** |
| Brier score (lower is better) | 0.19417 | **0.10857** |
| Train 3-fold CV ROC-AUC mean | 76.60% | **85.17%** |
| Train 3-fold CV ROC-AUC std | 1.54 pp | **0.94 pp** |

## Confusion matrices

| Model | TN | FP | FN | TP |
|---|---:|---:|---:|---:|
| Logistic Regression | 1,142 | 451 | 122 | 285 |
| Random Forest | 1,497 | 96 | 187 | 220 |

## Findings
1. Random Forest is the stronger overall model on this split: it has higher accuracy, precision, F1, ROC-AUC, average precision, lower Brier score, and higher cross-validation ROC-AUC.
2. Logistic Regression has higher churn recall at threshold 0.50 (70.02% vs 54.05%); it catches more churners but generates substantially more false positives.
3. Random Forest has a substantially better precision/recall balance by F1 and substantially fewer false positives (96 vs 451).
4. Model choice is business-objective dependent. If missing churners is especially costly, threshold tuning or a higher-recall policy still needs validation.
5. The 15.9 calibrated Random Forest is a calibrated variant of the Random Forest family; its results should not be treated as an independent model family in this comparison.

## Provisional recommendation
Carry Random Forest forward as the leading candidate for further validation because it has the strongest ROC-AUC, F1, average precision, Brier score, and CV ROC-AUC in this reproducible comparison. Do not mark it production-approved yet: calibration, subgroup performance, threshold business costs, drift monitoring, and deployment checks remain.

## Reproducibility and limitations
- Both model pipelines were executed successfully against the CSV in the working environment.
- Results match the aggregate metrics recorded in `reports/generated/ml_revalidation_results.json`.
- This is one stratified holdout plus training-only cross-validation, not external validation or temporal validation.
- Metrics do not establish that a retention intervention will prevent churn.
- No customer-level data, identifiers, or predictions are included in this report.
