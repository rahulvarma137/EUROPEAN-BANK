# Phase 15.7 — Model Explainability (Fresh Run)

## Scope
This phase evaluates global feature importance for the European Bank churn classifier using native Random Forest impurity importance, permutation importance on the held-out test set, and SHAP mean absolute values on a 200-row test sample.

## Execution configuration
- Source: `European_Bank.csv` (10,000 rows).
- Stratified split: 8,000 train / 2,000 test; test size 20%; random_state=42.
- Preprocessing: median imputation for numeric columns; most-frequent imputation and one-hot encoding for Geography and Gender.
- Model: RandomForestClassifier with 200 trees, min_samples_leaf=2, class_weight=balanced_subsample, random_state=42, n_jobs=1.
- Test ROC-AUC: **0.8562**.
- SHAP: successful; 200 held-out observations sampled.

The 200-tree configuration was used for this explainability run to keep execution practical. It is not an exact reproduction of the 400-tree Phase 15.6 configuration; comparisons across phases must account for this difference.

## Main findings
- Age ranked first in native importance (0.2696), permutation importance (+0.1278 ROC-AUC), and mean absolute SHAP (0.1450).
- NumOfProducts ranked second in native importance (0.1403), permutation importance (+0.1134 ROC-AUC), and SHAP (0.0962).
- Balance was third in native importance (0.1369) and permutation importance (+0.0404 ROC-AUC).
- IsActiveMember had modest native importance (0.0406) but higher permutation importance (+0.0306 ROC-AUC) and SHAP impact (0.0650).
- HasCrCard had very low native importance (0.0164), near-zero/negative permutation effect (-0.0022), and low SHAP impact (0.0072).

## Interpretation cautions
- Native impurity importance can favor variables with many possible split points and should not be interpreted as causal influence.
- Permutation importance measures performance degradation when a feature is shuffled; correlated features can share or mask importance.
- Mean absolute SHAP indicates average contribution magnitude, not direction, causality, or an individual customer's outcome.
- The three measures answer different questions and their numerical scales are not directly comparable.
- These are model explanations, not causal evidence or proof that changing a feature will reduce churn.

## Privacy
Only aggregate feature-level statistics are published. No CustomerId, Surname, raw customer rows, or row-level SHAP values are stored in this report.

## Reproduction
Run:
```bash
python scripts/model_explainability.py --input path/to/European_Bank.csv --output reports/generated/model_explainability_results.json
```

## Status
The analysis was executed against the source CSV and SHAP succeeded. Repository unit tests are added in this phase; they must be run in CI or a project environment before being marked as passing.
