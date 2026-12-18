"""Customer 360: exact CustomerId lookup against the user's original CSV."""
from __future__ import annotations

import io
import pandas as pd
import streamlit as st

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
    "Year", "CustomerId", "CreditScore", "Age", "Tenure", "Balance",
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
    st.caption("REPORTING PERIOD · 2025")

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

st.markdown("### 01 · Secure source data")
st.info(
    "Upload your original 14-column European_Bank CSV here. The file is processed in this Streamlit session only; "
    "it is not committed to the public GitHub repository. Keep this source file private."
)
uploaded = st.file_uploader(
    "Upload original European_Bank.csv",
    type=["csv"],
    key="customer360_source_csv",
    help="Required columns include CustomerId and Surname. This page does not use the de-identified public cohort files.",
)

if uploaded is not None:
    try:
        source = pd.read_csv(uploaded)
        missing = [c for c in REQUIRED_COLUMNS if c not in source.columns]
        if missing:
            st.session_state.pop("customer360_source", None)
            st.error("Source CSV is missing required columns: " + ", ".join(missing))
        elif len(source.columns) != 14:
            st.session_state.pop("customer360_source", None)
            st.error(f"Expected the original 14-column CSV; received {len(source.columns)} columns.")
        else:
            for column in NUMERIC_COLUMNS:
                source[column] = pd.to_numeric(source[column], errors="coerce")
            if source[REQUIRED_COLUMNS].isna().any().any():
                st.session_state.pop("customer360_source", None)
                st.error("The original source contains missing or non-numeric required values.")
            elif source["CustomerId"].duplicated().any():
                st.session_state.pop("customer360_source", None)
                st.error("Duplicate CustomerId values detected. Exact lookup is paused until IDs are unique.")
            elif source["CustomerId"].nunique() != len(source):
                st.session_state.pop("customer360_source", None)
                st.error("CustomerId uniqueness validation failed.")
            else:
                st.session_state["customer360_source"] = source
                st.success(
                    f"Source verified · {len(source):,} records · "
                    f"{source['CustomerId'].nunique():,} unique CustomerIds"
                )
    except Exception as exc:
        st.session_state.pop("customer360_source", None)
        st.error(f"Could not read the CSV: {exc}")

source = st.session_state.get("customer360_source")
if source is None:
    st.warning("Upload the original CSV to activate exact CustomerId search.")
    st.stop()

st.markdown("### 02 · Exact Customer ID search")
with st.form("customer360_lookup_form", clear_on_submit=False):
    customer_id_text = st.text_input(
        "Original CustomerId",
        placeholder="Enter the CustomerId exactly as it appears in your CSV",
        help="Example: 15634602. Do not enter the row number.",
    ).strip()
    submitted = st.form_submit_button("Search Customer", type="primary", use_container_width=True)

if submitted:
    if not customer_id_text:
        st.warning("Enter a CustomerId to search.")
        st.stop()
    try:
        customer_id = int(customer_id_text)
    except ValueError:
        st.error("CustomerId must be a valid numeric ID.")
        st.stop()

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
    return f"€{float(value):,.2f}"

st.markdown("---")
st.markdown(
    f'<div class="eb-eyebrow">EXACT SOURCE MATCH · CUSTOMER ID {int(customer["CustomerId"])}</div>'
    f'<div class="eb-brand">CUSTOMER DOSSIER</div>',
    unsafe_allow_html=True,
)
st.markdown(f"## {customer['Surname']} · {int(customer['CustomerId'])}")
st.caption("Identity fields are shown exactly as supplied in the private source CSV.")
status_col, exit_col, segment_col = st.columns(3)
status_col.metric("Relationship activity", "Active" if int(customer["IsActiveMember"]) else "Inactive")
exit_col.metric("Historical outcome", "Exited" if int(customer["Exited"]) else "Retained")
segment_col.metric("Customer value segment", str(derived_row["CustomerValueSegment"]))

st.markdown("### 03 · Personal & relationship profile")
personal = pd.DataFrame([
    ("CustomerId", int(customer["CustomerId"])),
    ("Surname", customer["Surname"]),
    ("Year", int(customer["Year"])),
    ("Age", int(customer["Age"])),
    ("Gender", customer["Gender"]),
    ("Geography", customer["Geography"]),
    ("Tenure (years)", int(customer["Tenure"])),
], columns=["Attribute", "Actual CSV value"])
st.dataframe(personal, hide_index=True, use_container_width=True)

st.markdown("### 04 · Financial profile")
financial = pd.DataFrame([
    ("Credit score", int(customer["CreditScore"])),
    ("Account balance", money(customer["Balance"])),
    ("Estimated salary", money(customer["EstimatedSalary"])),
    ("Financial value score", f"{float(derived_row['FinancialValueScore']):.4f} · relative cohort percentile score"),
    ("Customer value segment", str(derived_row["CustomerValueSegment"])),
], columns=["Metric", "Value"])
st.dataframe(financial, hide_index=True, use_container_width=True)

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
st.dataframe(relationship, hide_index=True, use_container_width=True)

st.markdown("### 06 · Risk & historical outcome")
risk = pd.DataFrame([
    ("Risk flag", str(derived_row["RiskFlag"])),
    ("High balance cohort", "Yes" if bool(derived_row["HighBalance"]) else "No"),
    ("High-balance threshold (75th percentile)", money(balance_q75)),
    ("Historical exit label", str(derived_row["ExitStatus"])),
    ("Age group", str(derived_row["AgeGroup"])),
], columns=["Indicator", "Result"])
st.dataframe(risk, hide_index=True, use_container_width=True)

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
st.dataframe(action_plan, hide_index=True, use_container_width=True)

st.markdown("### 09 · Complete source record")
st.dataframe(matched[REQUIRED_COLUMNS], hide_index=True, use_container_width=True)
csv_bytes = matched[REQUIRED_COLUMNS].to_csv(index=False).encode("utf-8-sig")
st.download_button(
    "Download this customer profile · CSV",
    data=csv_bytes,
    file_name=f"customer_{int(customer['CustomerId'])}_profile.csv",
    mime="text/csv",
    use_container_width=True,
)

st.caption(
    "Method note: CustomerId lookup is exact and unique against the uploaded original CSV. "
    "FinancialValueScore, RSI, EngagementScore, segment and risk flags are project-defined calculations, "
    "not bank-issued scores or validated future-churn predictions. The source contains no transaction, "
    "contact, interaction-history or exit-reason fields; these are not fabricated."
)
