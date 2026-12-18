# Phase 15.6 — Machine Learning Models Final Verification

**Project:** European Bank — Customer Engagement & Product Utilization Analytics for Retention Strategy  
**Repository:** rahulvarma137/EUROPEAN-BANK  
**Status:** PARTIALLY COMPLETE — historical model metrics documented; raw-data rerun, artifact verification and leakage audit remain open.

## 1. Evidence reviewed

The project research report records a Random Forest churn-classification workflow, engagement classification, K-Means customer segmentation, feature importance, model optimization and threshold comparison. It reports the following optimized churn-model metrics:

| Metric | Previously reported result |
|---|---:|
| Accuracy | 83.75% |
| ROC-AUC | 85.95% |
| Churn recall | 70.76% |
| F1-score | 63.93% |
| 3-fold CV ROC-AUC | 85.69% |

These values are transcribed as historical reported results. They have **not** been independently reproduced from the raw/master CSV or model artifacts during this audit.

## 2. What the metrics mean

- **Accuracy (83.75%):** share of all evaluated records classified correctly. It can be misleading when churn and non-churn classes are imbalanced.
- **ROC-AUC (85.95%):** ranking/discrimination performance across classification thresholds; it does not prove probability calibration.
- **Churn recall (70.76%):** share of actual churn cases identified by the model. The corresponding false-negative rate is approximately 29.24%, assuming the reported recall is for the churn class.
- **F1-score (63.93%):** harmonic mean of churn precision and churn recall. Precision is not reported in the reviewed research-report excerpt, so the F1 result cannot be fully cross-checked from the displayed summary alone.
- **3-fold CV ROC-AUC (85.69%):** average cross-validation ROC-AUC as reported. Fold-level scores, variation and exact splitting/preprocessing procedure are not available in the reviewed excerpt.

## 3. Verification findings

| Audit area | Finding | Status |
|---|---|---|
| Model family | Random Forest churn classification is explicitly described | Historically documented |
| Optimized model metrics | Five headline metrics are reported | Historically documented |
| Train/test split | Exact split ratio, stratification and sample counts not confirmed from reviewed excerpt | Pending |
| Preprocessing | Need proof that imputers, encoders, scalers and feature selection were fitted on training folds only | Pending |
| Data leakage | Research report itself flags leakage as a validation caveat | Open — critical |
| Class imbalance | Accuracy alone is insufficient; class counts, baseline and class-specific metrics required | Pending |
| Confusion matrix | TN, FP, FN and TP not available in reviewed excerpt | Pending |
| Precision | Not available in reviewed excerpt | Pending |
| Threshold selection | Threshold comparison is mentioned, but chosen threshold and validation-only selection evidence need verification | Pending |
| Cross-validation | 3-fold CV ROC-AUC 85.69% is reported; fold scores and pipeline-level CV evidence unavailable | Partial |
| Calibration | Research report flags calibration as a caveat; calibration curve/Brier score not verified | Open |
| Out-of-time validation | Research report flags this as a caveat; no temporal holdout evidence reviewed | Open |
| Model artifact | Serialized model, feature schema and reproducible training script not verified | Pending |
| Explainability | Feature importance is mentioned; importance stability and leakage review not verified | Pending |

## 4. Critical leakage and validation controls

Before treating the model as reliable, verify all of the following:

1. The target is `Exited`; it must never appear among predictor columns.
2. Exclude identifiers and direct target proxies. Investigate every feature's business meaning and timestamp availability.
3. Fit preprocessing, feature selection, resampling and hyperparameter tuning only inside training data / cross-validation folds.
4. Use a stratified holdout where appropriate, and keep the final test set untouched until model selection is complete.
5. Select the probability threshold using validation data only — never the final test set.
6. Compare against a simple baseline and report class prevalence.
7. Report precision, recall, F1, specificity, confusion matrix and ROC-AUC; consider PR-AUC for the minority churn class.
8. Check calibration before interpreting predicted probabilities as customer-level risk.
9. If observation dates permit, use an out-of-time test to evaluate future-period generalization.
10. Keep customer-level predictions and data private; publish aggregate, privacy-reviewed metrics only.

## 5. Interpretation and business limitations

The historical report's headline results suggest useful discrimination, but they do not establish production readiness. The absence of verified confusion-matrix counts, precision, calibration, out-of-time validation and leakage-free training evidence prevents a final model sign-off.

A churn model is a prioritization aid, not proof that a customer will leave. Any retention action should be reviewed for fairness, privacy, customer impact and operational suitability. The supplied project is educational analysis, not an operational bank scoring system.

## 6. Evidence still required for PASS

- Approved raw/master dataset and reproducible training notebook/script.
- Exact feature list and explicit exclusion of `Exited` and leakage-prone fields.
- Train/validation/test sample counts and class distribution.
- Pipeline code proving preprocessing is fit inside training folds.
- Full classification report and confusion matrix at the selected threshold.
- Precision, recall, F1, specificity, ROC-AUC and PR-AUC.
- Fold-level CV scores and variability.
- Threshold-selection record based only on validation data.
- Calibration diagnostics and, where dates permit, out-of-time evaluation.
- Model artifact/version, random seed, package versions and reproducible run instructions.

## 7. Audit decision

**Current decision: PARTIALLY COMPLETE — NOT APPROVED AS PRODUCTION-READY.**

Historical metrics are documented, but they remain unverified summary results. The source report itself identifies leakage, calibration and out-of-time validation as caveats. Do not advertise the model as production-ready or use the reported scores for individual customer decisions until the outstanding checks are completed.

No customer-level records, identifiers, model predictions or secrets are included in this document.

---
*Independent educational analytics. Predictive association is not causation, and historical test metrics do not guarantee future performance.*
