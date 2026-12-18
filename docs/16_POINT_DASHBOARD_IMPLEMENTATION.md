# 16-Point Executive Analytical Dashboard — Implementation Record

**Repository:** `rahulvarma137/EUROPEAN-BANK`  
**Branch:** `main`  
**Implementation date:** 18 December 2026

## Instruction alignment

The dashboard follows the recovered original dashboard instruction: one Executive Analytical Intelligence Report page, 16 analysis points in sequence, one global Geography filter, expandable point-level sections, and responsive Streamlit layout. It does not replace the separate seven-section Bank Profile framework.

Each analytical point contains:
1. Analysis Objective
2. Source Data
3. Data Preparation
4. Calculation Method / Formula
5. Detailed Output
6. Advanced Visualization where cohort output is available
7. Key Findings
8. Business Interpretation

## Implemented points

1. Customer Overview
2. Retention Intelligence
3. Churn Intelligence
4. Geography Analysis
5. Gender Analysis
6. Age Cohort Analysis
7. Engagement Analysis
8. Product Intelligence
9. Financial Overview
10. Premium Intelligence
11. Customer Value
12. RSI Intelligence
13. High-Balance Risk
14. Credit Card Analysis
15. Risk Intelligence
16. Retention Strategy

## Data and privacy behavior

- Accepts the 14-column source CSV through Streamlit upload or local `data/European_Bank.csv`.
- Checks required fields, expected row/column counts, missing values, duplicate rows, duplicate customer IDs, reporting year and binary fields.
- Applies one global Geography filter to all 16 points.
- Does not display CustomerId or Surname.
- Does not save uploaded records to the repository or write customer-level output files.
- Reconstructs FinancialValueScore, RSI and EngagementScore using the documented formulas.
- Does not invent historical RSI segment thresholds.
- Treats HasCrCard as card ownership, not card usage.
- Clearly distinguishes customer-level balances and estimated salaries from institutional bank financials.

## Known limitations / acceptance gates

- The approved CSV was not available in the implementation environment, so a live run against the source dataset has not yet been performed.
- The Streamlit app has not yet been visually tested on desktop, tablet and mobile.
- The original historical master dataset and RSI_Segment thresholds are not available for row-level reconstruction.
- EngagementScore and RSI are exploratory indicators, not validated behavioural or retention measures.
- The dataset has no transaction history, actual product names, channel activity, complaints, intervention outcomes or exit reasons.
- Cohort comparisons are descriptive and do not establish causality.
- Retention strategy recommendations are hypotheses; campaign impact requires a controlled experiment.
- This implementation is not a production bank decision system.

## Verification status

| Check | Status |
|---|---|
| `app.py` committed to the requested repository | PASS |
| README run instructions updated | PASS |
| Single-page 16-point structure authored | PASS |
| Global Geography filter authored | PASS |
| Privacy protections authored | PASS |
| Live execution with approved CSV | PENDING |
| Desktop / tablet / mobile visual QA | PENDING |
| Deployment verification | PENDING |

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```
