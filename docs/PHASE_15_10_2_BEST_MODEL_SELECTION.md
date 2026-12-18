# Phase 15.10 — Point 2: Best Model Selection

## 1. Objective

Select one leading churn-prediction candidate for the next validation and deployment-readiness stages. This is a model-selection decision for further evaluation, not authorization to make automated customer decisions or deploy the model.

## 2. Candidate models and evidence

The primary comparison uses the Phase 15.6 stratified holdout and training-only 3-fold cross-validation results (10,000 records; 8,000 train / 2,000 holdout; random_state=42; threshold 0.50).

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 71.35% | 85.85% |
| Churn precision | 38.72% | 69.62% |
| Churn recall | 70.02% | 54.05% |
| Churn F1 | 49.87% | 60.86% |
| ROC-AUC | 77.72% | 85.72% |
| Average precision | 46.79% | 68.03% |
| Brier score (lower is better) | 0.19417 | 0.10857 |
| Training 3-fold CV ROC-AUC mean | 76.60% | 85.17% |
| Training 3-fold CV ROC-AUC standard deviation | 1.54 pp | 0.94 pp |

Confusion matrices at threshold 0.50:

| Model | TN | FP | FN | TP |
|---|---:|---:|---:|---:|
| Logistic Regression | 1,142 | 451 | 122 | 285 |
| Random Forest | 1,497 | 96 | 187 | 220 |

Source: `reports/generated/ml_revalidation_results.json` and Phase 15.10 Point 1 comparison.

## 3. Selection criteria

The candidate is assessed on:
1. Discrimination: ROC-AUC and average precision.
2. Overall classification balance: F1, precision and recall.
3. Probability quality: Brier score, with calibration assessed separately.
4. Stability: mean and standard deviation of training cross-validation ROC-AUC.
5. Operational trade-offs: false negatives versus false positives.
6. Responsible use: subgroup performance, explainability, privacy, human review and monitoring.

Accuracy alone is not used as the selection criterion because churn is the minority class (20.37% overall).

## 4. Decision

**Selected leading candidate: Random Forest.**

Random Forest is selected to proceed as the primary candidate because it has stronger holdout ROC-AUC (85.72% vs 77.72%), average precision (68.03% vs 46.79%), F1 (60.86% vs 49.87%), precision (69.62% vs 38.72%) and lower Brier score (0.10857 vs 0.19417). Its training CV ROC-AUC is also higher (85.17% vs 76.60%) with lower fold-to-fold standard deviation.

**Benchmark retained: Logistic Regression.**

Logistic Regression remains the interpretable baseline and a useful alternative where catching a larger share of churners is prioritized. At threshold 0.50 its recall is higher (70.02% vs 54.05%), but it generates many more false positives (451 vs 96) and has lower precision.

## 5. Business interpretation

At the tested 0.50 threshold, the Random Forest holdout classified 220 churners as positive and missed 187 churners; it also flagged 96 retained customers as positive. Logistic Regression caught 285 churners and missed 122, but flagged 451 retained customers.

The right operating threshold depends on the relative business cost of:
- missing a customer who will churn (false negative);
- contacting or offering an incentive to a customer who would have stayed (false positive);
- the capacity and cost of retention teams and offers.

No cost matrix, campaign capacity limit or measured intervention uplift has yet been supplied. Therefore, the model family can be selected provisionally, but a final business threshold cannot be approved from F1 alone.

## 6. Evidence from calibration and threshold analysis

Phase 15.9 reports that sigmoid calibration reduced Brier score from approximately 0.10857 to 0.10371 for its 400-tree Random Forest run. Its exploratory F1-maximizing threshold was 0.31 (precision 62.32%, recall 63.39%, F1 62.85%).

Important limitation: the 0.31 threshold was selected by searching the reported holdout itself. Its performance is therefore exploratory and optimistic, not an unbiased final test estimate. Select the operational threshold on a separate validation set using explicit business costs, then evaluate once on an untouched test set.

The Phase 15.9 calibrated Random Forest is a calibrated version of the Random Forest family, not a separate candidate family. Its metrics must not be mixed with the Phase 15.6 comparison as if they came from an identical model run without checking model settings and split consistency.

## 7. Explainability and fairness conditions

- The Phase 15.7 explainability run used a 200-tree Random Forest, not the exact 400-tree Phase 15.6/15.9 candidate. Its feature rankings are useful diagnostic evidence, but must be regenerated for the final frozen model before approval.
- Phase 15.8 subgroup results also used a 200-tree Random Forest. They show substantial variation by geography and age group. These are descriptive model-performance gaps, not proof of discrimination or a legal fairness conclusion.
- Before deployment approval, rerun explainability and subgroup analysis using the exact final model artifact, same preprocessing, same split definition and final threshold.
- Do not use model scores as the sole basis for denying services, pricing, eligibility or other consequential decisions. Retention outreach should include human oversight and a documented customer-treatment policy.

## 8. Final selection status

**Status: PROVISIONALLY SELECTED — NOT PRODUCTION APPROVED.**

Random Forest advances as the leading candidate. Logistic Regression remains the benchmark. The selected candidate must still pass the following gates:

- [ ] Freeze and identify the exact model configuration and preprocessing pipeline.
- [ ] Re-run model comparison, calibration, explainability and subgroup analysis against that same frozen model.
- [ ] Choose a threshold on a separate validation set using approved business costs and campaign capacity.
- [ ] Evaluate once on a final untouched test set.
- [ ] Review subgroup error rates, small-sample uncertainty and applicable fairness requirements.
- [ ] Define human review, monitoring, drift alerts, rollback and retraining procedures.
- [ ] Confirm privacy/security controls and that only authorized, necessary data are processed.
- [ ] Obtain business-owner approval before any production use.

## 9. Reproducibility and privacy notes

This decision is based on aggregate metrics stored in the repository. The comparison is a single stratified holdout with 3-fold cross-validation on the training partition; it is not temporal or external validation. Historical model metrics were not reproduced. No customer-level records, names, identifiers, probabilities or predictions are included in this document.

## 10. Point 2 completion

The selection criteria, candidate comparison, provisional decision, business trade-offs, supporting calibration evidence, fairness/explainability caveats and approval gates are documented. Point 2 is complete as a **provisional model-selection record**. Production approval remains pending the gates above.
