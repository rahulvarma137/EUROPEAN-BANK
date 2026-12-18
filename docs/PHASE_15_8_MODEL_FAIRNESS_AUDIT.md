# Phase 15.8 — Model Fairness & Subgroup Performance

## Method
A fresh stratified 80/20 split (random_state=42) was used with the Phase 15.7 200-tree Random Forest configuration. The decision threshold is 0.50. Metrics were calculated on the held-out 2,000-row test set, then aggregated by Gender, Geography and AgeGroup.

## Overall test performance
- Accuracy: 85.60%
- ROC-AUC: 0.8562
- Precision: 68.77%
- Recall / TPR: 53.56%
- False positive rate: 6.21%

## Subgroup results

### Gender
- Female: n=930; recall 55.36%; FPR 8.61%; ROC-AUC 0.8419; selection rate 20.32%.
- Male: n=1,070; recall 51.15%; FPR 4.35%; ROC-AUC 0.8637; selection rate 11.96%.
- Largest Female/Male gap: selection rate 8.36 percentage points; TPR gap 4.22 pp; FPR gap 4.26 pp.

### Geography
- France: n=1,021; recall 44.00%; FPR 4.73%; ROC-AUC 0.8446.
- Germany: n=504; recall 68.21%; FPR 13.60%; ROC-AUC 0.8567.
- Spain: n=475; recall 46.91%; FPR 2.79%; ROC-AUC 0.8613.
- Geography TPR gap: 24.21 pp; FPR gap: 10.81 pp; selection-rate gap: 19.64 pp.

### Age groups
- 18–25: n=129; recall 9.09%; FPR 0.85%; ROC-AUC 0.7727.
- 26–35: n=695; recall 14.58%; FPR 1.39%; ROC-AUC 0.7705.
- 36–45: n=757; recall 40.65%; FPR 5.98%; ROC-AUC 0.7951.
- 46–55: n=263; recall 80.30%; FPR 32.06%; ROC-AUC 0.8229.
- 56–65: n=111; recall 68.52%; FPR 14.04%; ROC-AUC 0.8548.
- 66+: n=45; recall 57.14%; FPR 7.89%; ROC-AUC 0.8045.
- Age-group TPR gap: 71.21 pp; FPR gap: 31.21 pp; selection-rate gap: 54.72 pp.

## Interpretation
The largest observed threshold-based gaps occur across age groups and geography. Gender gaps are smaller but still visible. These results should trigger further review of calibration, threshold selection, sample sizes, and error costs before any operational use. The very small 66+ group (n=45) and 18–25 group (n=129) make estimates less stable.

This is a descriptive model audit, not a legal fairness certification. Differences can reflect underlying outcome prevalence, sampling, model behavior, or threshold choice. They do not establish causality or prove discriminatory treatment. Do not use these scores as the sole basis for decisions affecting customers.

## Privacy
Only aggregate subgroup statistics are stored. CustomerId, Surname, individual predictions, and customer-level records are excluded.

## Reproduction
```bash
python scripts/fairness_audit.py --input path/to/European_Bank.csv --output reports/generated/phase_15_8_fairness_results.json
```

## Status
Fresh test-set subgroup metrics were computed from the source CSV. Repository unit tests were added; do not mark CI as passed until the project test suite runs in CI.
