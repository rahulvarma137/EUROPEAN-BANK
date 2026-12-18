# Phase 15.5 — Fresh Statistical Hypothesis Revalidation

## Dataset
Original European_Bank.csv; 10,000 observations; overall churn 20.37%.

## Categorical association tests
Pearson chi-square tests show association between churn and:
- Activity status: χ²(1)=242.985, p=8.79e-55, Cramér's V=0.156.
- Geography: χ²(2)=301.255, p=3.83e-66, V=0.174.
- Gender: χ²(1)=112.919, p=2.25e-26, V=0.106.
- Number of products: χ²(3)=1503.629, p<1e-300, V=0.388.
- Age band: χ²(5)=1374.814, p=3.95e-295, V=0.371.
- Credit-card ownership: χ²(1)=0.471, p=0.492, V=0.0069 (not statistically significant).

## Subgroup rates
- Inactive: 1,302/4,849 = 26.85%; active: 735/5,151 = 14.27%.
- Inactive minus active: 12.58 percentage points; Newcombe 95% CI 11.01–14.15 pp; risk ratio 1.88.
- France 16.15%; Germany 32.44%; Spain 16.67%.
- Female 25.07%; male 16.46%.
- Products: 1=27.71%; 2=7.58%; 3=82.71%; 4=100%.
- Age bands: 18–25=7.53%; 26–35=8.50%; 36–45=19.62%; 46–55=50.57%; 56–65=48.32%; 66+=13.26%.
- Card holders 20.18%; non-card holders 20.81%.

## Multiple testing
One-vs-rest subgroup comparisons are adjusted together using Benjamini-Hochberg false-discovery-rate control. Aggregate subgroup rates and selected confidence-interval summaries are in reports/generated/phase_15_5_statistical_results.json. The reproducible script emits the complete one-vs-rest confidence intervals and adjusted p-values when run against the source CSV.

## Interpretation and limits
These are unadjusted observational associations, not causal effects. Chi-square tests assess association across each full categorical variable; one-vs-rest comparisons are exploratory and FDR-adjusted. Small groups (especially product count 4 and age 66+) should be interpreted with sample sizes and confidence intervals. Card ownership shows no evidence of an association in this dataset.

## Status
Fresh statistical revalidation complete for the listed dimensions. This does not complete Phase 15 overall; master-file row-level matching, dashboard, ML reproduction, explainability/fairness and deployment checks remain separate.
