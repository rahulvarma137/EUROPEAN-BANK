# Phase 15.5 — Statistical Analysis & Hypothesis Testing Audit

**Project:** European Bank — Customer Engagement & Product Utilization Analytics for Retention Strategy  
**Repository:** rahulvarma137/EUROPEAN-BANK  
**Status:** PARTIALLY COMPLETE — activity-status test recalculated from published cohort counts; other subgroup tests and raw-data reproducibility remain pending.

## 1. Statistical audit approach

The research is retrospective and observational. Tests can identify evidence of association in the supplied historical records; they cannot establish that a factor caused a customer to exit.

Use a two-sided significance level of alpha = 0.05 unless a different threshold is pre-registered. Report effect sizes and confidence intervals alongside p-values. For multiple subgroup comparisons, apply an appropriate multiplicity adjustment (for example, Holm) and identify the family of tests in advance.

## 2. Activity status vs historical exit — recalculated from reported counts

### Hypotheses

- H0: Historical exit status is independent of activity status (equivalently, active and inactive customers have the same exit proportion).
- H1: Historical exit status is associated with activity status (the exit proportions differ).

### 2 × 2 contingency table

| Activity group | Exited | Not exited | Total |
|---|---:|---:|---:|
| Active | 735 | 4,416 | 5,151 |
| Inactive | 1,302 | 3,547 | 4,849 |
| Total | 2,037 | 7,963 | 10,000 |

### Results

| Statistic | Result |
|---|---:|
| Active exit rate | 14.2691% |
| Inactive exit rate | 26.8509% |
| Absolute difference (inactive − active) | 12.5818 percentage points |
| 95% CI for difference (Newcombe/Wilson) | 11.01 to 14.15 percentage points |
| Pearson chi-square (1 df, no continuity correction) | 243.7604 |
| p-value | 5.95 × 10⁻⁵⁵ |
| Cramér's V | 0.1561 |
| Inactive-to-active exit-rate ratio | 1.8818× |

**Interpretation:** At the 5% significance level, reject H0 for this comparison. The observed difference is statistically significant, and the effect-size measure indicates a modest association (Cramér's V ≈ 0.156). The result is not causal evidence.

**Reproducibility note:** This test was recalculated from the cohort counts recorded in the prior research report (735/5,151 active exits; 1,302/4,849 inactive exits). It was not recomputed from the raw CSV in this repository audit. The test is therefore a summary-count reanalysis, not a fresh row-level rerun.

## 3. Other planned hypothesis tests — not yet calculated

| Comparison | Null hypothesis | Recommended test | Status |
|---|---|---|---|
| Geography × Exited | Exit status is independent of geography | Pearson chi-square; inspect expected counts; consider exact/Monte Carlo method if sparse | Pending exact country exit counts |
| Product count × Exited | Exit status is independent of product-count group | Pearson chi-square; inspect sparse cells; exact/Monte Carlo alternative if needed | Pending raw contingency table |
| Age group × Exited | Exit status is independent of age band | Pearson chi-square; document age-band definitions | Pending raw contingency table |
| Gender × Exited | Exit status is independent of gender | Pearson chi-square or two-proportion test | Pending exact group counts |
| Card ownership × Exited | Exit status is independent of card ownership | Pearson chi-square / two-proportion test | Pending row-level rerun |
| Balance / salary vs Exited | Distribution/association differs by exit status | Welch t-test only if assumptions are defensible; otherwise Mann–Whitney; logistic regression for adjusted association | Pending distribution and assumption checks |

Do not infer p-values from rounded percentages. Exact numerators and denominators are required.

## 4. Assumptions and diagnostics to record

1. Each customer record should represent an independent observational unit.
2. Cohort categories must be mutually exclusive and correctly coded.
3. For Pearson chi-square, inspect expected cell counts; if sparse, use Fisher's exact test for 2×2 tables or a suitable exact/Monte Carlo approach for larger tables.
4. For continuous variables, inspect distributions, outliers and variance differences before selecting parametric tests.
5. State whether tests are exploratory or pre-specified.
6. Correct for multiple comparisons when testing several groups or outcomes.
7. Report missing-data handling and the analytical sample size for every test.

## 5. Reporting standard

Every inferential result should include:
- H0 and H1;
- test name and test statistic;
- degrees of freedom where applicable;
- exact p-value (or a clear upper bound);
- effect size;
- confidence interval;
- sample size and group counts;
- assumptions/diagnostics;
- a plain-language, non-causal interpretation.

Statistical significance should not be confused with business importance. A small p-value can occur with a large sample even when the effect is modest.

## 6. Outstanding work before sign-off

- Re-run the activity test from the approved raw/master CSV and compare with the aggregate-count calculation above.
- Calculate geography, product-count, age, gender and card-ownership contingency tables from raw data.
- Run suitable omnibus tests and post-hoc comparisons with multiplicity control where justified.
- Calculate effect sizes and confidence intervals for each planned comparison.
- Check assumptions and sparse cohorts, especially 3-product and 4-product groups.
- Save reproducible test code, package versions and machine-readable result tables in the repository.
- Confirm that no p-values or inferential claims are invented from rounded percentages.

## 7. Audit decision

**Current decision: PARTIALLY COMPLETE.**

The activity-status comparison has been independently recalculated from the previously reported exact group counts and shows a statistically significant association. Other subgroup tests have not been calculated in this audit. Final PASS requires raw-data reruns, diagnostics, effect sizes and reproducible result files.

No customer-level data is included in this public repository document.

---
*Independent educational statistical analysis. Association does not establish causation; results are not a production banking decision rule.*
