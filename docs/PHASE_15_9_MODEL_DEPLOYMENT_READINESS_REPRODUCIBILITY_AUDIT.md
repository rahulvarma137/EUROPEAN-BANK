# Phase 15.9 — Model Deployment Readiness & Reproducibility Audit

**Project:** European Bank — Customer Engagement & Product Utilization Analytics for Retention Strategy  
**Repository:** rahulvarma137/EUROPEAN-BANK  
**Status:** NOT READY FOR PRODUCTION — research metrics are documented, but reproducible training and deployment evidence is incomplete.

## 1. Audit objective

Determine whether the reported churn model can be independently reproduced, versioned, deployed safely, monitored and rolled back. A model is not deployment-ready merely because a report contains accuracy or ROC-AUC values.

## 2. Evidence reviewed

The banking research report records a previously reported optimized Random Forest result:

| Metric | Reported value |
|---|---:|
| Accuracy | 83.75% |
| ROC-AUC | 85.95% |
| Churn recall | 70.76% |
| F1-score | 63.93% |
| 3-fold CV ROC-AUC | 85.69% |

The report flags remaining validation concerns, including leakage, calibration and out-of-time validation. These metrics are transcribed from the report; they have not been freshly reproduced from the source CSV or a saved model in this audit.

The reviewed project materials do not establish the existence of a complete, executable banking training pipeline, serialized model artifact, locked environment, inference interface, deployment configuration or monitoring implementation. HR analytics artifacts found during file search belong to a separate project and are excluded from this banking audit.

## 3. Readiness checklist

| Area | Required evidence | Audit result |
|---|---|---|
| Source data | Approved, versioned source dataset and schema | PARTIAL — dataset profile documented; reproducible source snapshot not verified here |
| Data preparation | Executable cleaning and feature pipeline | NOT VERIFIED |
| Feature contract | Ordered feature names, types, allowed values and missing-value policy | NOT VERIFIED |
| Train/test design | Saved split strategy, stratification and leakage controls | PARTIAL — concerns documented; executable split not verified |
| Training code | Version-controlled script/notebook that rebuilds the model | NOT VERIFIED |
| Reproducibility | Fixed seeds, package versions and repeatable metrics | NOT VERIFIED |
| Model artifact | Serialized model, checksum, model card and version | NOT VERIFIED |
| Evaluation | Confusion matrix, precision, recall, F1, ROC-AUC and threshold rationale | PARTIAL — historical aggregate metrics reported |
| Validation | Calibration, out-of-time and independent holdout checks | NOT COMPLETE |
| Inference interface | Tested batch or API prediction contract | NOT VERIFIED |
| Security | Secrets management, access controls and data minimization | NOT VERIFIED |
| Monitoring | Input drift, prediction drift, outcome performance and subgroup monitoring | NOT IMPLEMENTED / NOT VERIFIED |
| Operations | Logging, alerting, rollback and retraining runbook | NOT VERIFIED |
| Governance | Human review, fairness evidence and approval record | NOT COMPLETE |

## 4. Minimum reproducibility package

Before deployment, the repository should contain:

1. src/data_validation.py — schema, type, range, uniqueness and missingness checks.
2. src/preprocessing.py — reusable transformations fitted on training data only.
3. src/train.py — deterministic training entry point with documented configuration.
4. src/evaluate.py — holdout metrics, confusion matrix, threshold analysis and calibration.
5. src/predict.py — inference function using the exact saved preprocessing/model pipeline.
6. models/ — versioned model artifact only when safe and appropriate to publish; otherwise use controlled private artifact storage.
7. reports/model_card.md — intended use, exclusions, training data, metrics, limitations and approvals.
8. requirements.txt or a lock file — pinned, tested dependencies.
9. tests/ — schema, preprocessing, prediction-contract and regression tests.
10. docs/ — model runbook, monitoring plan and rollback procedure.

Do not commit customer-level records, CustomerIds, names, credentials, access tokens or private model inputs to a public repository. Keep sensitive artifacts in approved restricted storage and publish only privacy-reviewed aggregate evidence.

## 5. Deployment architecture requirements

A controlled deployment should separate:

- Training: offline, versioned and reproducible; no automatic retraining on unreviewed data.
- Validation gate: block release if data checks, performance, calibration, fairness or privacy checks fail.
- Model registry/artifact storage: retain model version, checksum, training-data reference and approval.
- Inference: validate incoming schema and reject invalid or out-of-range inputs safely.
- Monitoring: record aggregate operational metrics without exposing customer identifiers.
- Human review: use risk outputs only to prioritize supportive retention review, not to automatically restrict services or pricing.
- Rollback: retain the last approved model and a tested procedure to revert.

The current audit does not assert that this architecture has been implemented.

## 6. Monitoring and retraining plan

At minimum, define and review:

- Input schema failures, missingness and invalid-value rates.
- Feature distribution drift against the approved training baseline.
- Prediction score distribution and alert volume.
- Delayed outcome-based precision, recall, F1 and ROC-AUC when reliable labels become available.
- Calibration and threshold performance.
- Subgroup performance and fairness metrics by approved group definitions.
- Data freshness, pipeline failures, latency and service availability.
- Model version and data lineage for every evaluation period.

Set alert thresholds using baseline measurements and business risk; do not invent universal numeric limits. Retraining should require fresh representative data, repeat evaluation, approval and a documented release decision.

## 7. Release gates

A production release must be blocked until all of the following are evidenced:

- Reproducible end-to-end training from an approved data snapshot.
- Leakage-safe preprocessing and validation.
- Independently reproduced performance metrics and documented threshold.
- Calibration and out-of-time evaluation.
- Completed explainability and fairness evidence.
- Security and privacy review.
- Tested inference contract and automated tests.
- Monitoring, incident response and rollback runbooks.
- Named human owner and documented approval.

## 8. Audit decision

**Decision: NOT READY FOR PRODUCTION.**

Historical model metrics are available in the research report, but this is not sufficient to establish reproducibility or operational readiness. Training code, saved banking model artifact, dependency lock, inference interface, automated tests, calibration evidence, out-of-time validation and monitoring/rollback implementation remain unverified or incomplete.

This decision does not mean the educational analysis is invalid. It means the current evidence supports research reporting, not a claim of a deployed or production-validated churn prediction service.

No customer-level records, identifiers, predictions, secrets or credentials are included in this document.

---
*Independent educational analytics audit. Production deployment requires fresh technical, privacy, security, fairness and stakeholder validation.*
