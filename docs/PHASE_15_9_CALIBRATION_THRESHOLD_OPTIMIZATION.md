# Phase 15.9 — Model Calibration & Decision Threshold Optimization

## Fresh execution — verified
- Source dataset: `European_Bank.csv` (10,000 rows; aggregate-only output).
- Outer stratified train/test split: 80/20, random_state=42 (8,000 train / 2,000 test).
- Model: RandomForestClassifier, 400 trees, min_samples_leaf=2, class_weight=balanced_subsample, random_state=42.
- Calibration: sigmoid (Platt scaling), 3-fold StratifiedKFold fitted on the training partition.
- The 2,000-row test partition was used for reporting and threshold exploration. The best-F1 threshold below is therefore exploratory, not a deployment-ready unbiased threshold.

## Calibration comparison on test partition

| Metric | Raw probabilities | Calibrated probabilities |
|---|---:|---:|
| Brier score (lower is better) | 0.10857 | 0.10371 |
| ROC-AUC | 0.85718 | 0.85936 |

Calibration improved the Brier score by approximately 0.00486 and ROC-AUC by approximately 0.00218 on this split. Calibration bins are included in `reports/generated/phase_15_9_calibration_threshold_results.json`.

## Threshold comparison

| Test metric | Threshold 0.50 | Exploratory best-F1 0.31 |
|---|---:|---:|
| Accuracy | 86.15% | 84.75% |
| Precision | 74.25% | 62.32% |
| Recall | 48.89% | 63.39% |
| F1 | 58.96% | 62.85% |
| Specificity | 95.67% | 90.21% |
| True positives | 199 | 258 |
| False positives | 69 | 156 |
| False negatives | 208 | 149 |
| True negatives | 1,524 | 1,437 |

At 0.31, the model identifies 59 more churn cases (TP) and misses 59 fewer churn cases (FN), at the cost of 87 additional false positives. Accuracy and precision decline while recall and F1 improve.

## Interpretation and limitations
- Threshold 0.50 is more conservative and produces higher precision and accuracy on this test split.
- Threshold 0.31 is a candidate for a higher-recall outreach strategy, but it is selected by maximizing F1 on this same reported test partition; its performance is optimistically biased.
- Do not deploy either threshold solely from this analysis. Select a threshold on a separate validation set using outreach capacity and the business costs of missed churn versus unnecessary contact, then evaluate once on an untouched final test set.
- Better Brier score does not prove perfect calibration or business effectiveness. Review calibration bins and monitor drift.
- This is predictive analysis; it does not demonstrate that outreach will prevent churn.

## Automated tests and execution
- Script executed successfully against the source CSV in the working environment.
- Focused tests: **3 passed** using `PYTHONPATH=. pytest -q tests/test_calibration_threshold_optimization.py`.
- This is not a full-repository test or CI run.

Reproduce:
```bash
python scripts/calibration_threshold_optimization.py --input path/to/European_Bank.csv --output reports/generated/phase_15_9_calibration_threshold_results.json
PYTHONPATH=. pytest -q tests/test_calibration_threshold_optimization.py
```

## Privacy
Only aggregate metrics and calibration-bin summaries are committed. No CustomerId, Surname, raw rows, or individual probabilities are stored.
