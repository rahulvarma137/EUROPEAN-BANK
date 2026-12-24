"""Customer 360: exact CustomerId lookup against the user's original CSV."""
from __future__ import annotations

import io
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from src.data_pipeline import prepare
from src.theme import apply_theme

st.set_page_config(
    page_title="European Bank | Customer 360",
    page_icon="💗",
    layout="wide",
)
apply_theme()

REQUIRED_COLUMNS = [
    "Year", "CustomerId", "Surname", "CreditScore", "Geography", "Gender",
    "Age", "Tenure", "Balance", "NumOfProducts", "HasCrCard",
    "IsActiveMember", "EstimatedSalary", "Exited",
]
NUMERIC_COLUMNS = [
    "Year", "CreditScore", "Age", "Tenure", "Balance",
    "NumOfProducts", "HasCrCard", "IsActiveMember", "EstimatedSalary", "Exited",
]

st.markdown(
    '<div class="eb-bankbar eb-bankbar-main"><div><div class="eb-bankbar-brand">EUROPEAN BANK</div><div class="eb-bankbar-sub">PRIVATE BANKING · INTELLIGENCE DIVISION</div></div><div class="eb-bankbar-status">CUSTOMER 360<br><strong>INTELLIGENCE DOSSIER</strong></div></div>',
    unsafe_allow_html=True,
)
nav_a, nav_b, nav_c, nav_d = st.columns([1, 1.35, 1, 1.25], gap="small")
with nav_a:
    st.page_link("app.py", label="Portfolio", icon=":material/account_balance:")
with nav_b:
    st.page_link("pages/03_Customer_360.py", label="Customer 360", icon=":material/person_search:")
with nav_c:
    st.page_link("pages/02_Project_Reports.py", label="Reports", icon=":material/description:")
with nav_d:
    st.caption(f"REPORTING PERIOD · {st.session_state.get('eb_client_reporting_period', '2025')}")

st.markdown(
    """
    <div class="eb-hero">
      <div class="eb-eyebrow">PRIVATE BANKING · CUSTOMER INTELLIGENCE</div>
      <div class="eb-brand">CUSTOMER 360</div>
      <div class="eb-hero-title">Personal Customer Intelligence Dossier</div>
      <div class="eb-hero-copy">Search by the original CustomerId in your source CSV. The result is an exact record match, enriched only with documented project calculations.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("### 01 · Automatic customer data source")
st.caption("Customer records load automatically from the public European Bank GitHub repository. No repeated CSV upload is required.")

def load_public_customer_source():
    """Load the original CSV from this public GitHub repository without an upload step."""
    from urllib.request import urlopen
    from urllib.error import HTTPError, URLError

    repo = "rahulvarma137/EUROPEAN-BANK"
    branch = "main"
    candidate_paths = [
        "European_Bank.csv",
        "data/European_Bank.csv",
        "datasets/European_Bank.csv",
        "data/European_Bank(4).csv",
        "European_Bank(4).csv",
    ]
    errors = []
    for path in candidate_paths:
        url = f"https://raw.githubusercontent.com/{repo}/{branch}/{path}"
        try:
            with urlopen(url, timeout=25) as response:
                raw_csv = response.read()
            return pd.read_csv(io.BytesIO(raw_csv)), path
        except HTTPError as exc:
            if exc.code != 404:
                errors.append(f"{path}: HTTP {exc.code}")
        except (URLError, TimeoutError) as exc:
            errors.append(f"{path}: {type(exc).__name__}")
    st.error(
        "Original customer CSV was not found in the public GitHub repository. "
        "Place it at the repository root as 'European_Bank.csv' (recommended), "
        "or in data/European_Bank.csv, then reload this page."
    )
    if errors:
        st.caption("Source connection details: " + "; ".join(errors))
    st.stop()


try:
    active_client = st.session_state.get("eb_client_analytics_data") is not None
    client_raw = st.session_state.get("eb_client_raw_data")
    if active_client:
        if client_raw is None or "CustomerId" not in client_raw.columns:
            st.error("Client dataset is active, but it has no CustomerId column. Customer 360 exact lookup is unavailable for this upload; portfolio analytics continue to use the client dataset. Demo customer records are not substituted.")
            st.stop()
        source, source_path = client_raw.copy(), "active client upload"
        if "Surname" not in source.columns:
            source["Surname"] = "Client"
    else:
        source, source_path = load_public_customer_source()
    missing = [c for c in REQUIRED_COLUMNS if c not in source.columns]
    if missing:
        st.error("Source CSV is missing required columns: " + ", ".join(missing))
        st.stop()

    for column in NUMERIC_COLUMNS:
        source[column] = pd.to_numeric(source[column], errors="coerce")
    source["CustomerId"] = source["CustomerId"].astype(str).str.strip()
    if source["CustomerId"].eq("").any():
        st.error("Blank CustomerId values detected. Exact lookup is paused until IDs are complete.")
        st.stop()
    if source[REQUIRED_COLUMNS].isna().any().any():
        st.error("The public source contains missing or non-numeric required values.")
        st.stop()
    if source["CustomerId"].duplicated().any() or source["CustomerId"].nunique() != len(source):
        st.error("Duplicate CustomerId values detected. Exact lookup is paused until IDs are unique.")
        st.stop()

    st.session_state["customer360_source"] = source
    st.success(
        f"Customer source verified ({source_path}) · {len(source):,} records · "
        f"{source['CustomerId'].nunique():,} unique CustomerIds"
    )
except st.errors.StreamlitAPIException:
    raise

source = st.session_state.get("customer360_source")
if source is None:
    st.error("Customer source could not be loaded. Check that European_Bank.csv exists in the public repository.")
    st.stop()

st.markdown("### 02 · Exact Customer ID search")
with st.form("customer360_lookup_form", clear_on_submit=False):
    customer_id_text = st.text_input(
        "Original CustomerId",
        placeholder="Enter the CustomerId exactly as it appears in your CSV",
        help="Example: 15634602. Do not enter the row number.",
    ).strip()
    search_submitted = st.form_submit_button("Search Customer", type="primary", width="stretch")
    clear_submitted = st.form_submit_button("Clear search")

if clear_submitted:
    st.session_state.pop("customer360_selected_id", None)
    st.rerun()

if search_submitted:
    if not customer_id_text:
        st.warning("Enter a CustomerId to search.")
        st.stop()
    customer_id = customer_id_text
    matches = source.loc[source["CustomerId"].eq(customer_id)]
    if matches.empty:
        st.session_state.pop("customer360_selected_id", None)
        st.error(f"Customer Not Found · ID {customer_id_text} does not exist in the uploaded CSV.")
        st.stop()
    if len(matches) != 1:
        st.error("More than one row matched this CustomerId. Lookup blocked to prevent an incorrect profile.")
        st.stop()
    st.session_state["customer360_selected_id"] = customer_id

selected_id = st.session_state.get("customer360_selected_id")
if selected_id is None:
    st.caption("Enter a CustomerId and select Search Customer to open its dossier.")
    st.stop()

matched = source.loc[source["CustomerId"].eq(selected_id)]
if len(matched) != 1:
    st.error("The selected CustomerId no longer resolves to exactly one source record. Search again.")
    st.stop()

customer = matched.iloc[0]
try:
    derived, balance_q75 = prepare(source[[
        "Year", "CreditScore", "Geography", "Gender", "Age", "Tenure",
        "Balance", "NumOfProducts", "HasCrCard", "IsActiveMember",
        "EstimatedSalary", "Exited",
    ]].copy())
    derived_row = derived.loc[matched.index[0]]
except Exception as exc:
    st.error(f"Source matched, but project feature validation failed: {exc}")
    st.stop()

def yes_no(value):
    return "Yes" if int(value) == 1 else "No"

def money(value):
    return f"{float(value):,.2f} source units"

st.markdown("""
<style>
@media print {
  [data-testid="stSidebar"], header, footer, [data-testid="stToolbar"],
  [data-testid="stHeaderActionElements"], button, input, .stFileUploader,
  [data-testid="stForm"], [data-testid="stPageLink"], a[href] { display: none !important; }
  .block-container { max-width: 100% !important; padding: 0.5rem !important; }
  body, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background: white !important; color: black !important; }
  [data-testid="stDataFrame"], [data-testid="stTable"] { break-inside: avoid; }
  h1, h2, h3 { color: #24142d !important; break-after: avoid; }
  @page { size: A4; margin: 12mm; }
}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>
.st-key-customer-resume { background: linear-gradient(145deg,#050609,#0b0b12 55%,#100b13); border:1px solid rgba(244,114,182,.42); border-radius:22px; padding:clamp(16px,2.4vw,30px); box-shadow:0 18px 55px rgba(0,0,0,.42); color:#f8fafc; }
.st-key-customer-resume [data-testid="stMarkdownContainer"] p, .st-key-customer-resume [data-testid="stCaptionContainer"], .st-key-customer-resume label { color:#d7d3df !important; }
.st-key-customer-resume h1,.st-key-customer-resume h2,.st-key-customer-resume h3,.st-key-customer-resume h4 { color:#fff1f7 !important; text-shadow:0 0 18px rgba(244,114,182,.20); }
.st-key-customer-resume strong,.st-key-customer-resume b { color:#ff8fc5 !important; }
.st-key-customer-resume [data-testid="stMetricValue"] { color:#ffadd2 !important; text-shadow:0 0 16px rgba(244,114,182,.20); }
.st-key-customer-resume [data-testid="stDataFrame"],.st-key-customer-resume [data-testid="stTable"] { background:#0b0c12 !important; border:1px solid rgba(244,114,182,.22); border-radius:12px; }
.st-key-customer-resume [data-testid="stAlert"] { background:#15101a !important; color:#f8eaf2 !important; border-color:rgba(244,114,182,.35) !important; }
.st-key-customer-resume [data-testid="stButton"] button { border:1px solid #ed75b1 !important; color:#fff !important; background:linear-gradient(100deg,#8d285e,#c64b89) !important; }
@media print { @page { size:A4; margin:12mm; } body,[data-testid="stAppViewContainer"],[data-testid="stMain"],.st-key-customer-resume { background:#07080c !important; color:#f8fafc !important; -webkit-print-color-adjust:exact !important; print-color-adjust:exact !important; } .st-key-customer-resume h1,.st-key-customer-resume h2,.st-key-customer-resume h3,.st-key-customer-resume h4 { color:#fff1f7 !important; } .st-key-customer-resume strong,.st-key-customer-resume b,.st-key-customer-resume [data-testid="stMetricValue"] { color:#ff9bc9 !important; } [data-testid="stSidebar"],header,footer,[data-testid="stToolbar"],[data-testid="stHeaderActionElements"],button,input,.stFileUploader,[data-testid="stForm"],[data-testid="stPageLink"],a[href] { display:none !important; } .block-container { max-width:100% !important; padding:0 !important; } [data-testid="stDataFrame"],[data-testid="stTable"] { break-inside:avoid; } }
</style>
""", unsafe_allow_html=True)

with st.container(key="customer-resume"):
    st.markdown("---")
    st.markdown(
        f'<div class="eb-eyebrow">EXACT SOURCE MATCH · CUSTOMER ID {str(customer["CustomerId"])}</div>'
        f'<div class="eb-brand">CUSTOMER DOSSIER</div>',
        unsafe_allow_html=True,
    )
    st.markdown(f"## {customer['Surname']} · Customer Resume")
    st.caption("Identity fields are shown exactly as supplied in the private source CSV.")

    identity_cols = st.columns(4)
    identity_cols[0].markdown(f"**Customer ID**  \n<span style='color:#ff9bc9'>{str(customer['CustomerId'])}</span>", unsafe_allow_html=True)
    identity_cols[1].markdown(f"**Country**  \n<span style='color:#ff9bc9'>{customer['Geography']}</span>", unsafe_allow_html=True)
    identity_cols[2].markdown(f"**Age**  \n<span style='color:#ff9bc9'>{int(customer['Age'])} years</span>", unsafe_allow_html=True)
    identity_cols[3].markdown(f"**Customer Status**  \n<span style='color:#ff9bc9'>{'Active' if int(customer['IsActiveMember']) else 'Inactive'}</span>", unsafe_allow_html=True)

    st.markdown("### Executive Intelligence Summary")
    kpi_cols = st.columns(4)
    kpi_cols[0].metric("Financial Position", money(customer["Balance"]))
    kpi_cols[1].metric("Engagement Score", f"{float(derived_row['EngagementScore']):.1f}")
    kpi_cols[2].metric("Customer Value", str(derived_row["CustomerValueSegment"]))
    kpi_cols[3].metric("Risk Indicator", str(derived_row["RiskFlag"]))

    summary_parts = [
        f"Customer is based in {customer['Geography']} and has a {int(customer['Age'])}-year age profile.",
        f"Relationship activity is {'Active' if int(customer['IsActiveMember']) else 'Inactive'}.",
        f"Customer value segment is {derived_row['CustomerValueSegment']} with an engagement score of {float(derived_row['EngagementScore']):.1f}.",
        f"Historical outcome: {'Exited' if int(customer['Exited']) else 'Retained'} (not a future churn prediction).",
    ]
    st.info(" ".join(summary_parts))
    status_col, exit_col, segment_col = st.columns(3)
    status_col.metric("Relationship activity", "Active" if int(customer["IsActiveMember"]) else "Inactive")
    exit_col.metric("Historical outcome", "Exited" if int(customer["Exited"]) else "Retained")
    segment_col.metric("Customer value segment", str(derived_row["CustomerValueSegment"]))
    
    print_col, note_col = st.columns([1, 2])
    with print_col:
        if st.button("Print / Save as PDF", type="primary", width="stretch"):
            components.html("<script>window.parent.print();</script>", height=0)
    with note_col:
        st.caption("Read-only customer resume · Use your browser Print dialog and choose Save as PDF.")
    
    st.markdown("### 03 · Personal & relationship profile")
    personal = pd.DataFrame([
        ("CustomerId", str(customer["CustomerId"])),
        ("Surname", customer["Surname"]),
        ("Year", int(customer["Year"])),
        ("Age", int(customer["Age"])),
        ("Gender", customer["Gender"]),
        ("Geography", customer["Geography"]),
        ("Tenure (years)", int(customer["Tenure"])),
    ], columns=["Attribute", "Actual CSV value"])
    st.dataframe(personal, hide_index=True, width="stretch")
    
    st.markdown("### 04 · Financial profile")
    financial = pd.DataFrame([
        ("Credit score", int(customer["CreditScore"])),
        ("Account balance", money(customer["Balance"])),
        ("Estimated salary", money(customer["EstimatedSalary"])),
        ("Financial value score", f"{float(derived_row['FinancialValueScore']):.4f} · relative cohort percentile score"),
        ("Customer value segment", str(derived_row["CustomerValueSegment"])),
    ], columns=["Metric", "Value"])
    st.dataframe(financial, hide_index=True, width="stretch")
    
    st.markdown("### 05 · Product & engagement profile")
    relationship = pd.DataFrame([
        ("Number of products", int(customer["NumOfProducts"])),
        ("Product depth", str(derived_row["ProductDepth"])),
        ("Credit card", yes_no(customer["HasCrCard"])),
        ("Active member", yes_no(customer["IsActiveMember"])),
        ("Engagement score", f"{float(derived_row['EngagementScore']):.1f} · project-defined indicator"),
        ("RSI", f"{float(derived_row['RSI']):.1f} · project-defined indicator"),
        ("Activity status", str(derived_row["ActivityStatus"])),
    ], columns=["Metric", "Value"])
    st.dataframe(relationship, hide_index=True, width="stretch")
    
    st.markdown("### 06 · Risk & historical outcome")
    risk = pd.DataFrame([
        ("Risk flag", str(derived_row["RiskFlag"])),
        ("High balance cohort", "Yes" if bool(derived_row["HighBalance"]) else "No"),
        ("High-balance threshold (75th percentile)", money(balance_q75)),
        ("Historical exit label", str(derived_row["ExitStatus"])),
        ("Age group", str(derived_row["AgeGroup"])),
    ], columns=["Indicator", "Result"])
    st.dataframe(risk, hide_index=True, width="stretch")
    
    st.markdown("### 07 · Evidence-led problem diagnosis")
    signals = []
    if int(customer["IsActiveMember"]) == 0:
        signals.append(("Inactive relationship indicator", "The source marks this customer as inactive.", "Review recent service experience and customer needs."))
    if int(customer["NumOfProducts"]) == 1:
        signals.append(("Single-product relationship", "The source records one product for this customer.", "Check whether additional services genuinely fit the customer's needs; do not assume under-utilisation."))
    if bool(derived_row["HighBalance"]) and int(customer["IsActiveMember"]) == 0:
        signals.append(("High-balance inactive combination", "Balance is in the cohort's top quartile and activity is marked inactive.", "Prioritise a human relationship review and confirm the customer's preferences."))
    if int(customer["Exited"]) == 1:
        signals.append(("Historical exit", "The source records Exited = 1 for this customer.", "Treat as a historical outcome; investigate available reasons separately because this CSV has no exit-reason field."))
    if not signals:
        signals.append(("No rule-based alert from current indicators", "The selected rule checks did not identify one of the configured signals.", "Continue normal service monitoring; absence of a flag does not prove absence of a problem."))
    
    for title, evidence, action in signals:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.write("Evidence: " + evidence)
            st.write("Suggested review: " + action)
    
    st.markdown("### 08 · Customer action plan")
    action_plan = pd.DataFrame(
        [(title, "Review", action, "Record follow-up outcome") for title, _, action in signals],
        columns=["Detected signal", "Priority", "Recommended action", "Success measurement"],
    )
    st.dataframe(action_plan, hide_index=True, width="stretch")
    
    
    st.markdown("### 09 · Measurable Customer Intelligence")
    cohort = source.copy()
    idx = matched.index[0]
    
    def pct_rank(column):
        return float(cohort[column].rank(pct=True, method="average").loc[idx] * 100)
    
    def cohort_stats(mask):
        group = cohort.loc[mask]
        if group.empty:
            return 0, float("nan")
        return int(len(group)), float(group["Exited"].mean() * 100)
    
    def fmt_pct(value):
        return "Not measurable" if pd.isna(value) else f"{value:.2f}%"
    
    geo_n, geo_churn = cohort_stats(cohort["Geography"].eq(customer["Geography"]))
    gender_n, gender_churn = cohort_stats(cohort["Gender"].eq(customer["Gender"]))
    age_n, age_churn = cohort_stats(derived["AgeGroup"].eq(derived_row["AgeGroup"]))
    product_n, product_churn = cohort_stats(cohort["NumOfProducts"].eq(customer["NumOfProducts"]))
    active_n, active_churn = cohort_stats(cohort["IsActiveMember"].eq(customer["IsActiveMember"]))
    overall_churn = float(cohort["Exited"].mean() * 100)
    balance_mean = float(cohort["Balance"].mean())
    salary_mean = float(cohort["EstimatedSalary"].mean())
    credit_mean = float(cohort["CreditScore"].mean())
    tenure_mean = float(cohort["Tenure"].mean())
    products_mean = float(cohort["NumOfProducts"].mean())
    rsi_pct = float(derived["RSI"].rank(pct=True, method="average").loc[idx] * 100)
    engagement_pct = float(derived["EngagementScore"].rank(pct=True, method="average").loc[idx] * 100)
    value_pct = float(derived["FinancialValueScore"].rank(pct=True, method="average").loc[idx] * 100)
    balance_ratio = (float(customer["Balance"]) / float(customer["EstimatedSalary"]) * 100) if float(customer["EstimatedSalary"]) else float("nan")
    product_max = float(cohort["NumOfProducts"].max())
    product_capacity = float(customer["NumOfProducts"]) / product_max * 100 if product_max else float("nan")
    
    metrics_50 = [
        ("01", "Customer ID", str(str(customer["CustomerId"])), "Exact source identifier"),
        ("02", "Surname", str(customer["Surname"]), "Original CSV"),
        ("03", "Record year", str(int(customer["Year"])), "Calendar year"),
        ("04", "Geography", str(customer["Geography"]), "Original CSV"),
        ("05", "Gender", str(customer["Gender"]), "Original CSV"),
        ("06", "Age", f"{int(customer['Age'])} years", "Years"),
        ("07", "Age group", str(derived_row["AgeGroup"]), "Project age bands"),
        ("08", "Tenure", f"{int(customer['Tenure'])} years", "Years"),
        ("09", "Tenure percentile", fmt_pct(pct_rank("Tenure")), "Percentile in 10,000-customer cohort"),
        ("10", "Credit score", f"{int(customer['CreditScore'])}", "Source score"),
        ("11", "Credit score percentile", fmt_pct(pct_rank("CreditScore")), "Percentile in cohort"),
        ("12", "Account balance", money(customer["Balance"]), "Source currency units"),
        ("13", "Balance percentile", fmt_pct(pct_rank("Balance")), "Percentile in cohort"),
        ("14", "Estimated salary", money(customer["EstimatedSalary"]), "Source currency units"),
        ("15", "Salary percentile", fmt_pct(pct_rank("EstimatedSalary")), "Percentile in cohort"),
        ("16", "Number of products", str(int(customer["NumOfProducts"])), "Products"),
        ("17", "Product depth", str(derived_row["ProductDepth"]), "Project classification"),
        ("18", "Product-count percentile", fmt_pct(pct_rank("NumOfProducts")), "Percentile in cohort"),
        ("19", "Credit card", yes_no(customer["HasCrCard"]), "Source 0/1 field"),
        ("20", "Active member", yes_no(customer["IsActiveMember"]), "Source 0/1 field"),
        ("21", "Exited label", str(int(customer["Exited"])), "Source 0/1 field"),
        ("22", "Historical outcome", str(derived_row["ExitStatus"]), "Historical, not forecast"),
        ("23", "Activity status", str(derived_row["ActivityStatus"]), "Project classification"),
        ("24", "Financial Value Score", f"{float(derived_row['FinancialValueScore']):.4f}", "50% balance rank + 30% salary rank + 20% credit-score rank"),
        ("25", "Customer value segment", str(derived_row["CustomerValueSegment"]), "Dataset quartile segment"),
        ("26", "Financial value percentile", fmt_pct(value_pct), "Rank of Financial Value Score"),
        ("27", "Relationship Strength Index", f"{float(derived_row['RSI']):.1f}", "60 × active + 10 × product count"),
        ("28", "RSI percentile", fmt_pct(rsi_pct), "Percentile in cohort"),
        ("29", "Engagement Score", f"{float(derived_row['EngagementScore']):.1f}", "50 × active + 10 × min(products,3) + 2 × tenure"),
        ("30", "Engagement percentile", fmt_pct(engagement_pct), "Percentile in cohort"),
        ("31", "High-balance threshold", money(balance_q75), "Cohort 75th percentile"),
        ("32", "High-balance flag", "Yes" if bool(derived_row["HighBalance"]) else "No", "Balance ≥ cohort 75th percentile"),
        ("33", "Rule-based risk flag", str(derived_row["RiskFlag"]), "Priority rule, not validated probability"),
        ("34", "Geography cohort size", f"{geo_n:,}", "Customers in same geography"),
        ("35", "Geography churn rate", fmt_pct(geo_churn), "Exited share in same geography"),
        ("36", "Gender cohort size", f"{gender_n:,}", "Customers in same gender group"),
        ("37", "Gender churn rate", fmt_pct(gender_churn), "Exited share in same gender group"),
        ("38", "Age-group cohort size", f"{age_n:,}", "Customers in same age band"),
        ("39", "Age-group churn rate", fmt_pct(age_churn), "Exited share in same age band"),
        ("40", "Product cohort size", f"{product_n:,}", "Customers with same product count"),
        ("41", "Product cohort churn rate", fmt_pct(product_churn), "Exited share with same product count"),
        ("42", "Activity cohort size", f"{active_n:,}", "Customers with same activity flag"),
        ("43", "Activity cohort churn rate", fmt_pct(active_churn), "Exited share with same activity flag"),
        ("44", "Overall cohort churn rate", fmt_pct(overall_churn), "Exited share across full cohort"),
        ("45", "Overall cohort retention", fmt_pct(100-overall_churn), "1 − overall churn rate"),
        ("46", "Balance vs cohort mean", money(float(customer["Balance"])-balance_mean), "Customer balance minus cohort mean"),
        ("47", "Salary vs cohort mean", money(float(customer["EstimatedSalary"])-salary_mean), "Customer salary minus cohort mean"),
        ("48", "Credit score vs cohort mean", f"{float(customer['CreditScore'])-credit_mean:+.2f}", "Customer score minus cohort mean"),
        ("49", "Tenure vs cohort mean", f"{float(customer['Tenure'])-tenure_mean:+.2f} years", "Customer tenure minus cohort mean"),
        ("50", "Product count vs cohort mean", f"{float(customer['NumOfProducts'])-products_mean:+.2f}", "Customer product count minus cohort mean"),
    ]
    st.caption("All cohort measurements are calculated from the automatically loaded, validated source file. Percentiles show relative position, not quality grades or approval decisions.")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Financial Value", f"{float(derived_row['FinancialValueScore']):.3f}")
    k2.metric("Engagement", f"{float(derived_row['EngagementScore']):.0f}")
    k3.metric("RSI", f"{float(derived_row['RSI']):.0f}")
    k4.metric("Value percentile", f"{value_pct:.1f}%")
    metrics_df = pd.DataFrame(metrics_50, columns=["#", "KPI / Resume point", "Measured result", "Measurement / basis"])
    st.dataframe(metrics_df, hide_index=True, width="stretch", height=1050)
    
    st.markdown("### 10 · Cohort benchmark and measurement")
    benchmark = pd.DataFrame([
        ("Geography", str(customer["Geography"]), geo_n, fmt_pct(geo_churn)),
        ("Gender", str(customer["Gender"]), gender_n, fmt_pct(gender_churn)),
        ("Age group", str(derived_row["AgeGroup"]), age_n, fmt_pct(age_churn)),
        ("Product count", str(int(customer["NumOfProducts"])), product_n, fmt_pct(product_churn)),
        ("Activity status", str(derived_row["ActivityStatus"]), active_n, fmt_pct(active_churn)),
        ("Entire cohort", "All customers", len(cohort), fmt_pct(overall_churn)),
    ], columns=["Benchmark group", "Customer's group", "Group size", "Historical churn rate"])
    st.dataframe(benchmark, hide_index=True, width="stretch")
    
    st.markdown("### 11 · Complete source record")
    source_record = matched[REQUIRED_COLUMNS].copy()
    st.dataframe(source_record, hide_index=True, width="stretch")

    # A single workbook preserves the full dossier as separate, clearly named sheets.
    dossier_buffer = io.BytesIO()
    with pd.ExcelWriter(dossier_buffer, engine="openpyxl") as writer:
        personal.to_excel(writer, sheet_name="Personal Profile", index=False)
        financial.to_excel(writer, sheet_name="Financial Profile", index=False)
        relationship.to_excel(writer, sheet_name="Product Engagement", index=False)
        risk.to_excel(writer, sheet_name="Risk Outcome", index=False)
        action_plan.to_excel(writer, sheet_name="Action Plan", index=False)
        metrics_df.to_excel(writer, sheet_name="50 KPI Resume", index=False)
        benchmark.to_excel(writer, sheet_name="Cohort Benchmark", index=False)
        source_record.to_excel(writer, sheet_name="Source Record", index=False)

    export_left, export_right = st.columns(2)
    with export_left:
        st.download_button(
            "Download complete dossier · Excel",
            data=dossier_buffer.getvalue(),
            file_name=f"customer_{str(customer['CustomerId'])}_dossier.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="customer360_complete_dossier_xlsx",
            width="stretch",
        )
    with export_right:
        st.download_button(
            "Download 50-point KPI resume · CSV",
            data=metrics_df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"customer_{str(customer['CustomerId'])}_50_point_resume.csv",
            mime="text/csv",
            key="customer360_kpi_resume_csv",
            width="stretch",
        )

    st.caption(
        "Method note: CustomerId lookup is exact and unique against the automatically loaded original CSV. "
        "FinancialValueScore, RSI, EngagementScore, segment and risk flags are project-defined calculations, "
        "not bank-issued scores or validated future-churn predictions. The source contains no transaction, "
        "contact, interaction-history or exit-reason fields; these are not fabricated."
    )
    