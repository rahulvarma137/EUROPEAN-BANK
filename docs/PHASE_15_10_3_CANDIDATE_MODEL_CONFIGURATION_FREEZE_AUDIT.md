# Phase 15.10 — Point 3: Candidate Model Configuration Freeze Audit

**Project:** European Bank — Customer Engagement & Product Utilization Analytics  
**Repository:** rahulvarma137/EUROPEAN-BANK  
**Branch:** main  
**Audit date:** 2026-12-18  
**Status:** REPRODUCIBLE CANDIDATE TRAINING COMPLETED LOCALLY — FINAL MODEL FREEZE / PRODUCTION APPROVAL PENDING

## 1. Objective

Record one traceable candidate configuration and validate it through a reproducible train/validation/test process. This is a controlled educational model evaluation, not production approval.

## 2. Evidence reviewed

- `scripts/ml_revalidation.py`
- `reports/generated/ml_revalidation_results.json`
- `scripts/calibration_thresholds.py`
- `reports/generated/phase_15_9_calibration_results.json`
- `scripts/calibration_threshold_optimization.py`
- `reports/generated/phase_15_9_calibration_threshold_results.json`
- `docs/PHASE_15_10_1_FINAL_MODEL_COMPARISON.md`
- `docs/PHASE_15_10_2_BEST_MODEL_SELECTION.md`
- `scripts/train_candidate_model.py`
- `reports/generated/phase_15_10_3_training_results.json`

## 3. Frozen candidate configuration for this validation run

| Setting | Configuration |
|---|---|
| Estimator | RandomForestClassifier |
| Trees | 400 |
| min_samples_leaf | 2 |
| class_weight | balanced_subsample |
| random_state | 42 |
| n_jobs | -1 |
| Numeric features | CreditScore, Age, Tenure, Balance, NumOfProducts, HasCrCard, IsActiveMember, EstimatedSalary |
| Categorical features | Geography, Gender |
| Numeric imputation | Median |
| Categorical imputation | Most frequent |
| Categorical encoding | OneHotEncoder(handle_unknown="ignore") |
| Target | Exited |
| Excluded fields | CustomerId, Surname, Year |

## 4. Source dataset validation

The supplied source file was checked locally before training:

| Check | Observed |
|---|---:|
| Rows / columns | 10,000 / 14 |
| Dataset year | 2025 |
| Missing cells | 0 |
| Duplicate rows | 0 |
| Duplicate CustomerId values | 0 |
| Exited positive rows | 2,037 |
| Historical target rate | 20.37% |

Source SHA-256: `31be60acb8660d5a343b85debd4ad444953305d855834ea0dd09f11c659002a2`

The fingerprint identifies the exact source file used and does not expose customer records.

## 5. Reproducible split and validation method

A stratified 60/20/20 split was used:

- Training: 6,000 rows (random_state=42)
- Validation: 2,000 rows (random_state=43 on the remaining 80%)
- Final test: 2,000 rows (isolated first; random_state=42)

Three-fold stratified ROC-AUC cross-validation was run on the training partition only. Preprocessing and estimator are contained in one scikit-learn Pipeline. The F1-maximizing classification threshold was selected on the validation partition only. The final test partition was evaluated after threshold selection and was not used to tune the model.

## 6. Results

### Training-only cross-validation

- Fold ROC-AUC: 0.84328, 0.83393, 0.85858
- Mean ROC-AUC: **0.84526**
- Standard deviation: 0.01244

### Validation-selected threshold

- Selection rule: maximum validation F1
- Selected threshold: **0.41437**
- Validation F1: 0.65660
- Validation ROC-AUC: 0.88159

### Untouched final test results at the validation-selected threshold

| Metric | Result |
|---|---:|
| Accuracy | 84.30% |
| Precision (churn) | 61.71% |
| Recall (churn) | 60.20% |
| F1 (churn) | 0.60945 |
| ROC-AUC | 0.85851 |
| Average precision | 0.67800 |
| Brier score | 0.10897 |

At the default 0.50 threshold, final test F1 was 0.59155, precision 69.31%, and recall 51.60%. The selected threshold therefore increases recall/F1 in this test sample while reducing precision. Threshold choice is a business trade-off, not an automatic approval.

## 7. Runtime and artifact integrity

Observed local runtime versions:

- Python 3.13.5
- pandas 2.2.3
- NumPy 2.3.5
- scikit-learn 1.8.0
- joblib 1.5.3

Training duration observed: approximately 2.54 seconds.

A fitted preprocessing-plus-estimator pipeline was serialized to the private local runtime, not committed to GitHub.

Artifact SHA-256: `d2611f5fc2a8afddf0cfd5bb6716c829e5aa8a5840f4e3a1897d6d52795c7c1a`

The artifact is not present in the repository. The script requires an explicit artifact path so a model binary is not accidentally written to a public repository.

## 8. Privacy and responsible-use controls

No raw customer rows, names, CustomerIds, row-level predictions, credentials, or model binary are included in the committed results. Only aggregate metrics and a one-way source/artifact fingerprint are recorded. This model must not be used as the sole basis for consequential customer decisions.

## 9. Remaining limitations

- One retrospective 2025 dataset only; no independent temporal or external validation.
- Validation threshold selection and final test evaluation are separated, but the final threshold still requires business review.
- No prospective pilot or operational monitoring evidence.
- No production deployment approval.
- Explainability and subgroup analyses must be reconciled to this exact trained pipeline and split before any stronger model-freeze claim.

## 10. Point 3 decision

**TRAINING AND LOCAL ARTIFACT INTEGRITY CHECK COMPLETED. FINAL MODEL FREEZE / PRODUCTION APPROVAL REMAINS PENDING.**

The candidate training process is now reproducible from the committed script. The private fitted artifact remains outside GitHub. The result JSON contains aggregate metrics only.
