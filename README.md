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


## Reviewer-feedback improvements

The dashboard explicitly distinguishes recorded product ownership/depth from actual product utilization. `NumOfProducts` and `HasCrCard` do not provide transaction frequency, spend, recency or product-level usage. The `FinancialValueScore` is an exploratory percentile-rank proxy, not profitability or customer lifetime value.

Statistical revalidation reports chi-square association tests, Cramer's V, Wilson subgroup confidence intervals, Newcombe confidence intervals for subgroup-versus-rest differences and Benjamini-Hochberg false-discovery-rate adjusted p-values. The reproducible script derives cohort counts from the supplied dataset rather than hard-coding the 2025 cohort.

The public dashboard data remains a single 2025 snapshot without stable customer IDs. Multi-period retention trends are therefore not estimated. A tested longitudinal helper is available for future dated customer-period snapshots with a stable pseudonymous key; it returns aggregate period and repeat-customer summaries only. See [Reviewer Improvements & Longitudinal Readiness](docs/REVIEWER_IMPROVEMENTS_AND_LONGITUDINAL_READINESS.md).

These changes are additive. The existing 16 analytical sections, filters, KPIs, downloads, dark theme, privacy boundary and no-login experience remain in place.


## Client portfolio upload and reporting

The main **Portfolio** page accepts a customer-level CSV, XLSX or XLS file. The public 2025 cohort remains the default demonstration dataset until a client upload is selected. A valid upload switches the Portfolio calculations to that dataset for the current Streamlit session and updates the displayed reporting-period label.

Required analytical columns:
- `Year` (or a reporting date/period field from which the year can be derived)
- `CreditScore`, `Geography`, `Gender`, `Age`, `Tenure`, `Balance`
- `NumOfProducts`, `HasCrCard`, `IsActiveMember`, `EstimatedSalary`, `Exited`

Optional fields: a unique `CustomerId` (or supported customer-ID alias) enables exact Customer 360 lookup; `Surname` is optional. Portfolio analytics discard direct identifiers before feature engineering. For a single-period Portfolio upload, each customer ID must be nonblank and unique. Identical analytical profiles are allowed because different customers can share the same measured attributes. If no customer key is supplied, row-level duplicates cannot reliably be distinguished from separate people.

The upload must contain customer-level records, not pre-aggregated monthly totals. `Exited` and the binary flags must use 0/1 values. A single reporting month is a snapshot, not a time trend. The upload is session-scoped and is not written to the public repository. Clear the upload to return to the 2025 demo.

## Multi-period and lifecycle upload workspace

Open **Multi-Year** from the dashboard navigation or run `streamlit run pages/04_Multi_Year_Analytics.py`. Clients can upload one combined CSV/Excel file or multiple period files, map a stable pseudonymous customer key and reporting date, and optionally map an explicit binary exit flag (0=retained, 1=exited). The workspace validates period records, rejects duplicate customer-period rows, and produces aggregate period churn (only when a valid exit flag is supplied) plus repeat-customer retention between consecutive snapshots. Results can be downloaded as Excel/CSV, and a sample CSV template is provided.

Important interpretation: a customer absent from the next snapshot is classified as "not observed again", not automatically as churn. Without an explicit exit/status field, churn rates are not estimated. A copied current-state status is not a valid historical exit event. Uploads should be de-identified; do not upload names, account numbers, card numbers, phone numbers or other direct identifiers. The app does not add uploaded records to the public repository or manufacture historical data.
