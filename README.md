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

## Data privacy
Do not commit raw customer-level data, names, customer IDs, account information, credentials, or other personal data. Keep source datasets locally or in an approved private storage location. Publish only aggregated, privacy-reviewed outputs.

## Dashboard
The repository now includes `app.py`, a single-page Executive Analytical Intelligence Report with the 16 requested analysis points in the agreed sequence and one global Geography filter. Each point presents its objective, source fields, preparation, formula, detailed output, visualization (where cohort data is available), key findings, and business interpretation.

Run locally:
```bash
streamlit run app.py
```

Upload the approved `European_Bank.csv` (14 original columns) in the app, or place it at `data/European_Bank.csv`. The app does not write uploaded customer records to disk or display customer IDs and surnames. Keep the source dataset out of Git.

## Current status
The repository is the single source of truth. The dashboard implementation is committed; it still requires a local runtime check with the approved dataset and visual review on desktop and mobile before it can be called verified or deployment-ready.

## Run locally
1. Create and activate a Python virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Add an approved dataset to the local data directory (never commit private records).
4. Start the app after `app.py` has been implemented: `streamlit run app.py`

## Important analytical limitations
This project is educational and is not affiliated with any real bank. Observational customer data does not establish causality. Derived scores are exploratory indicators, not official bank measures or validated customer lifetime value. The available dataset does not provide detailed product names, transaction histories, digital activity, complaints, service interactions, or customer exit reasons.

## Deployment
Use the GitHub repository as the source of truth and connect this repository to the chosen Streamlit hosting service. Configure secrets and private data outside source control.
