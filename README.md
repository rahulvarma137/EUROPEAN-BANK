# European Bank — Customer Engagement & Product Utilization Analytics

An educational analytics project focused on customer engagement, product utilization, churn-risk analysis, retention strategy, and an executive Streamlit dashboard.

## Project goals
- Validate and document the customer dataset.
- Perform exploratory, statistical, and predictive analysis.
- Build transparent customer engagement and risk indicators.
- Translate findings into retention actions and measurable KPIs.
- Publish an executive-friendly, responsive Streamlit dashboard.

## Repository structure
```
.
├── app.py
├── pages/
├── utils/
├── data/
├── notebooks/
├── src/
├── models/
├── reports/
├── docs/
├── tests/
├── .github/workflows/
├── requirements.txt
├── .gitignore
└── README.md
```

## Public dataset and privacy
The dashboard automatically loads a public, de-identified 2025 cohort from `data/public_customer_cohort_01.csv` through `data/public_customer_cohort_11.csv`. The published version removes the direct identifiers `CustomerId` and `Surname`; it contains 10,000 analytical records and 12 fields. Do not add names, customer IDs, account details, credentials, or other direct identifiers. This is de-identification, not a guarantee against re-identification from combinations of demographic and financial attributes.

## Dashboard
The repository now includes `app.py`, a single-page Executive Analytical Intelligence Report with the 16 requested analysis points in the agreed sequence and one global Geography filter. Each point presents its objective, source fields, preparation, formula, detailed output, visualization (where cohort data is available), key findings, and business interpretation.

Run locally:
```bash
streamlit run app.py
```

The dashboard automatically loads the public 12-column dataset from GitHub and caches it for one hour. No CSV upload is required. The public dataset is split into eleven numbered CSV parts.

## Current status
The repository is the single source of truth. The dashboard implementation is committed; it still requires a local runtime check with the approved dataset and visual review on desktop and mobile before it can be called verified or deployment-ready.

## Run locally
1. Create and activate a Python virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. The deployed dashboard fetches the approved public dataset from GitHub automatically.
4. Start the app after `app.py` has been implemented: `streamlit run app.py`

## Important analytical limitations
This project is educational and is not affiliated with any real bank. Observational customer data does not establish causality. Derived scores are exploratory indicators, not official bank measures or validated customer lifetime value. The available dataset does not provide detailed product names, transaction histories, digital activity, complaints, service interactions, or customer exit reasons.

## Deployment
Use the GitHub repository as the source of truth and connect this repository to the chosen Streamlit hosting service. Configure secrets and private data outside source control.
