# Phase 15.9 — Model Calibration & Decision Threshold Optimization

## Fresh run configuration
- Source dataset: European_Bank.csv (10,000 rows).
- Outer stratified train/test split: 80/20, random_state=42.
- Inner validation split: 25% of the outer training set, random_state=43.
- Model: RandomForestClassifier, 200 trees, min_samples_leaf=2, class_weight=balanced_subsample, random_state=42.
- The threshold was selected using validation data only; the outer test set was kept untouched for final comparison.

## Calibration on the untouched test set
- ROC-AUC: **0.8558**
- Brier score: **0.1097** (lower is better).
- Mean predicted probability: 25.14%.
- Observed churn rate: 20.35%.

The mean predicted probability exceeds the observed rate, indicating aggregate overprediction on this test sample. Quantile-bin comparisons also show overprediction across much of the low-to-middle probability range. The highest-risk bin is closer to the observed rate. This suggests the raw probabilities should not be treated as perfectly calibrated.

## Threshold selection
The best threshold by validation F1 on a 0.10–0.90 grid (step 0.01) was **0.41**. It was then evaluated once on the untouched test set.

| Test metric | Threshold 0.50 | Threshold 0.41 |
|---|---:|---:|
| Accuracy | 85.55% | 84.10% |
| Precision | 69.41% | 60.93% |
| Recall | 51.84% | 60.93% |
| F1 | 59.35% | 60.93% |
| Predicted positive rate | 15.20% | 20.35% |
| True positives | 211 | 248 |
| False positives | 93 | 159 |
| False negatives | 196 | 159 |

Moving from 0.50 to 0.41 found 37 additional churn cases (TP increase), while producing 66 additional false positives. Recall increased by about 9.09 percentage points and F1 increased by about 1.58 points; precision and accuracy declined.

## Recommendation and limitations
- 0.41 is a candidate threshold when missing a likely churn customer is considered more costly than contacting an additional non-churn customer.
- 0.50 is more conservative and yields higher precision and accuracy in this test.
- Do not deploy a threshold based on F1 alone. A business cost matrix (cost of missed churn vs cost of outreach) and operational contact capacity should determine the final policy.
- The Brier score is a proper scoring rule but is not sufficient alone; inspect calibration plots and consider calibration methods using cross-validation or a dedicated calibration set before using probabilities as customer-level risk estimates.
- This analysis is descriptive and does not demonstrate that outreach will prevent churn.

## Privacy
Only aggregate model metrics and calibration-bin summaries are committed. No CustomerId, Surname, raw rows, or individual probabilities are stored.

## Reproduction
```bash
python scripts/calibration_thresholds.py --input path/to/European_Bank.csv --output reports/generated/phase_15_9_calibration_results.json
```

## Verification status
The analysis was executed against the source CSV in the working environment. The three focused unit tests for the threshold metric helper passed (3/3). This is not a full-repository test or CI run.
