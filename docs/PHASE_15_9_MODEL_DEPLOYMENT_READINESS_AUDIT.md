# Phase 15.9 — Model Deployment Readiness & Reproducibility Audit

**Project:** European Bank — Customer Engagement & Retention Analytics  
**Repository:** rahulvarma137/EUROPEAN-BANK  
**Audit status:** PARTIALLY COMPLETE — NOT APPROVED FOR PRODUCTION DEPLOYMENT  
**Audit date:** 2026-12-18

## 1. Audit objective

Assess whether the reported churn-model work can be reproduced, packaged, deployed, monitored and safely operated. This document records evidence gaps; it does not claim that a live model or deployment has been tested.

## 2. Evidence currently available

The banking project research documentation reports the following historical model metrics:

- Accuracy: 83.75%
- ROC-AUC: 85.95%
- Churn recall: 70.76%
- F1-score: 63.93%
- Three-fold cross-validation ROC-AUC: 85.69%

These values are transcribed from project research records. They have not been independently reproduced in this audit from the original CSV, training notebook, serialized model or prediction outputs.

The research records also identify further validation needs, including leakage controls, threshold selection, calibration and out-of-time validation.

## 3. Deployment-readiness checklist

| Area | Audit finding | Status |
|---|---|---|
| Source dataset and master dataset | Historical project records describe the datasets; fresh repository-level verification is not established here. | Pending |
| Reproducible training script/notebook | A complete executable, version-controlled training pipeline has not been verified. | Pending |
| Train/test split and preprocessing | Exact split, random seed and fitted preprocessing pipeline need reproducible evidence. | Pending |
| Model artifact | A versioned serialized model and checksum have not been verified. | Pending |
| Dependency management | A complete, tested and pinned environment for model training/inference has not been verified. | Pending |
| Evaluation report | Historical metrics are documented but not independently reproduced. | Partial |
| Threshold and calibration | Threshold rationale, calibration evidence and validation-only selection need documentation. | Pending |
| API/inference interface | A tested prediction interface, input schema and output contract have not been verified. | Pending |
| Automated tests | Unit, integration, schema and regression tests have not been verified. | Pending |
| CI/CD | An automated test/build/deployment workflow has not been verified. | Pending |
| Monitoring | Drift, data quality, prediction distribution, performance and alert procedures are not evidenced. | Pending |
| Rollback and versioning | Model registry/version rollback procedure has not been verified. | Pending |
| Security and privacy | Access control, secret handling, retention and logging safeguards need deployment-specific review. | Pending |
| Human oversight | Any future customer-level intervention must have appropriate human review and governance. | Required before operational use |

## 4. Minimum reproducibility package

Before a deployment decision, the repository should contain:

1. A documented data schema and approved, privacy-reviewed training-data access process.
2. A deterministic training entry point with fixed random seeds where applicable.
3. A preprocessing pipeline fitted only on training data.
4. A documented split strategy and untouched holdout evaluation.
5. A versioned model artifact or an approved reproducible model-build process.
6. A dependency lock or fully pinned requirements file.
7. A model card with intended use, exclusions, limitations and evaluation results.
8. Automated tests for schema validation, missing/unexpected values, prediction shape and model loading.
9. An inference contract defining required inputs, output probability, selected threshold and decision labels.
10. Monitoring, alerting, rollback and model-retraining governance.

## 5. Safe deployment conditions

Do not use historical research metrics as a guarantee of live performance. Do not deploy for individual customer decisions until the model has been reproduced, independently validated on representative and appropriately separated data, calibrated, fairness-reviewed, privacy-reviewed and approved by responsible stakeholders.

The current project is an independent educational analysis and must not be presented as an official bank system or as an operationally validated banking model.

## 6. What is needed to close this audit

- Original training notebook or script.
- Exact feature list and preprocessing pipeline.
- Train/validation/test split details and random seed.
- Versioned model artifact or reproducible training instructions.
- Fresh evaluation outputs, including confusion matrix, precision, recall, F1, ROC-AUC, PR-AUC and calibration.
- Threshold-selection rationale and subgroup evaluation.
- Dependency lock, tests and deployment configuration.
- Monitoring and rollback plan.

## 7. Final decision

**PARTIALLY COMPLETE — NOT APPROVED FOR PRODUCTION DEPLOYMENT.**

The project has historical model metrics documented, but the evidence currently reviewed is insufficient to certify reproducibility, deployment readiness, live reliability or operational safety. No deployment, model training rerun, artifact creation or live monitoring test is claimed by this audit.

---
*Privacy note: Commit only code, documentation and aggregated privacy-reviewed outputs. Do not commit customer-level records, names, CustomerIds, credentials, tokens or other confidential data.*
