# Phase 15.10 — Point 3: Candidate Model Configuration Freeze Audit

**Project:** European Bank — Customer Engagement & Product Utilization Analytics  
**Repository:** rahulvarma137/EUROPEAN-BANK  
**Branch:** main  
**Audit date:** 2026-12-18  
**Status:** CONFIGURATION BASELINE DOCUMENTED — FINAL MODEL FREEZE PENDING REPRODUCIBLE VALIDATION

## 1. Objective

Record one traceable candidate configuration for the next validation stages, and identify conflicting historical experiment settings. This is a configuration audit, not a fresh model training run, a serialized model artifact, or production approval.

## 2. Evidence reviewed

- `scripts/ml_revalidation.py`
- `reports/generated/ml_revalidation_results.json`
- `scripts/calibration_thresholds.py`
- `reports/generated/phase_15_9_calibration_results.json`
- `scripts/calibration_threshold_optimization.py`
- `reports/generated/phase_15_9_calibration_threshold_results.json`
- `docs/PHASE_15_10_1_FINAL_MODEL_COMPARISON.md`
- `docs/PHASE_15_10_2_BEST_MODEL_SELECTION.md`

## 3. Selected candidate baseline from Phase 15.10.1–15.10.2

The provisional leading candidate is the Random Forest pipeline in `scripts/ml_revalidation.py`:

| Setting | Recorded baseline |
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
| Split | Stratified 80/20, random_state=42 |
| CV | 3-fold stratified on training partition only |
| Default evaluation threshold | 0.50 |

Excluded fields: CustomerId, Surname and Year. Target: Exited.

## 4. Conflicting experiment configurations identified

The repository contains separate Phase 15.9 experiments that must not be merged as if they were the same fitted model:

1. `scripts/calibration_thresholds.py` uses a 200-tree Random Forest and an inner validation split (random_state=43) to select a threshold.
2. `scripts/calibration_threshold_optimization.py` uses a 400-tree Random Forest with sigmoid calibration and reports an exploratory threshold sweep on the outer holdout. Its own warning states that the best-F1 threshold is selected on the holdout and is optimistic.
3. The Phase 15.10.1 comparison uses the uncalibrated 400-tree Random Forest baseline at threshold 0.50.

Therefore, the 200-tree calibrated results, 400-tree calibrated results and uncalibrated comparison metrics are distinct experiments. Their metrics cannot be combined into one model card or used to claim a single frozen model has passed every validation.

## 5. Configuration decision

**Provisional candidate for the next controlled validation run:** the 400-tree uncalibrated Random Forest baseline specified in Section 3.

This choice follows the Phase 15.10.2 provisional selection. It does not mean the model has been frozen as a deployable artifact. The exact final candidate must be re-run from the approved source data with a single documented split and preprocessing pipeline before downstream calibration, explainability and subgroup evaluation are considered aligned.

## 6. Required freeze evidence

The following evidence is still required before the model can be marked frozen:

- [ ] Re-run the selected candidate from the approved source dataset and record its file fingerprint/version without publishing the dataset.
- [ ] Confirm the exact package versions and runtime environment.
- [ ] Save the complete fitted preprocessing + estimator pipeline as one versioned artifact in approved private storage; do not commit customer data or unreviewed binary artifacts.
- [ ] Record a model configuration file, artifact checksum and training-code commit.
- [ ] Use a validation partition for calibration/threshold selection and reserve an untouched final test partition for one-time evaluation.
- [ ] Re-run explainability and subgroup analysis against this exact candidate and split.
- [ ] Record limitations, intended use, human oversight and explicit non-production status.

## 7. Privacy and responsible-use controls

Do not commit raw customer records, CustomerIds, surnames, row-level predictions, credentials or secrets. This educational churn model must not be used as the sole basis for consequential customer decisions. Any future retention outreach requires human review, privacy controls and a documented customer-treatment policy.

## 8. Point 3 decision

**PARTIALLY COMPLETE — PROVISIONAL CONFIGURATION RECORDED; MODEL FREEZE NOT YET VERIFIED.**

The repository evidence supports identifying a provisional 400-tree Random Forest candidate. It does not support claiming that a final fitted artifact, unified calibration, final threshold, or production-ready model exists.
