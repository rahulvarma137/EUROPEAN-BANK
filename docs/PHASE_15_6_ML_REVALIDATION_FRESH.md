# Phase 15.6 — ML Model Revalidation

## Reproducible protocol
- Source: original European_Bank.csv (10,000 rows; churn prevalence 20.37%).
- Features: CreditScore, Age, Tenure, Balance, NumOfProducts, HasCrCard, IsActiveMember, EstimatedSalary, Geography and Gender.
- Excluded: CustomerId, Surname and constant Year.
- Split: stratified 80/20 holdout, random_state=42 (8,000 train / 2,000 test).
- Preprocessing: median numeric imputation; most-frequent categorical imputation; one-hot categorical encoding; scaling for logistic regression. All preprocessing is inside sklearn Pipelines to avoid leakage.
- Validation: 3-fold stratified ROC-AUC cross-validation on training partition only. Reported test metrics use the untouched holdout partition.
- Models: class-weighted Logistic Regression and Random Forest (400 trees, min_samples_leaf=2, balanced_subsample, random_state=42).

## Holdout results (threshold 0.50)
| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 71.35% | 85.85% |
| Churn precision | 38.72% | 69.62% |
| Churn recall | 70.02% | 54.05% |
| Churn F1 | 49.87% | 60.86% |
| ROC-AUC | 0.7772 | 0.8572 |
| Average precision | 0.4679 | 0.6803 |
| Brier score | 0.1942 | 0.1086 |

Random Forest confusion matrix: TN=1,497; FP=96; FN=187; TP=220.
Logistic Regression confusion matrix: TN=1,142; FP=451; FN=122; TP=285.

## Training-only 3-fold CV ROC-AUC
- Logistic Regression: mean 0.7660, SD 0.0154.
- Random Forest: mean 0.8517, SD 0.0094.

## Historical comparison
Previously reported historical values were Accuracy 83.75%, ROC-AUC 85.95%, Recall 70.76%, F1 63.93%, CV ROC-AUC 85.69%. The new Random Forest baseline is close on ROC-AUC but differs on accuracy, recall and F1. This is not proof of reproduction: the original model code, data split, feature set, threshold, CV procedure and fitted artifact were not available. Historical metrics remain UNVERIFIED.

## Interpretation
At the default 0.50 threshold, Random Forest has stronger precision and ROC-AUC, while Logistic Regression catches more churners (higher recall) at the cost of many more false positives. Threshold selection should be based on business costs and validated on a separate validation set, not optimized on the final test set.

## Status
A new baseline has been trained and evaluated reproducibly. The historical model is not reproduced. This does not constitute production approval, explainability, fairness validation or deployment readiness.
