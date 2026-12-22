"""Client upload page for genuine 2024–2026 multi-period retention analysis."""
from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.multi_period_upload import analyse_uploaded_periods
from src.theme import apply_plotly_theme, apply_theme

st.set_page_config(
    page_title="European Bank | Multi-Year Analytics",
    page_icon="📈",
    layout="wide",
)
apply_theme()

left, portfolio, customer, reports, upload = st.columns([2.1, 1, 1.2, 1, 1.25])
with left:
    st.markdown(
        '<div class="eb-bankbar"><div><div class="eb-bankbar-brand">EUROPEAN BANK</div><div class="eb-bankbar-sub">PRIVATE BANKING · INTELLIGENCE DIVISION</div></div><div class="eb-bankbar-status">CLIENT DATA<br><strong>MULTI-YEAR INTELLIGENCE</strong></div></div>',
        unsafe_allow_html=True,
    )
with portfolio:
    st.markdown('<div class="eb-nav-static">▣ &nbsp; Portfolio</div>', unsafe_allow_html=True)
with customer:
    st.page_link("pages/03_Customer_360.py", label="Customer 360", icon=":material/person_search:")
with reports:
    st.page_link("pages/02_Project_Reports.py", label="Reports", icon=":material/description:")
with upload:
    st.page_link("pages/04_Multi_Year_Analytics.py", label="Multi-Year", icon=":material/monitoring:")

st.markdown(
    """
    <div class="eb-hero">
      <div class="eb-eyebrow">CLIENT WORKSPACE · 2024–2026 · UPLOAD-DRIVEN ANALYSIS</div>
      <div class="eb-brand">MULTI-YEAR INTELLIGENCE</div>
      <div class="eb-hero-title">Client Data Upload & Retention Analytics</div>
      <div class="eb-hero-copy">Upload genuine customer snapshots and generate period-wise churn and repeat-customer retention insights.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.info(
    "This workspace does not contain fabricated 2024, 2025 or 2026 records. "
    "Upload your own genuine CSV/Excel snapshots. Files are processed for this app session; "
    "do not upload names, account numbers, card numbers, phone numbers or other direct identifiers."
)

st.subheader("1 · Upload customer-period data")
files = st.file_uploader(
    "Upload one combined file or multiple period files",
    type=["csv", "xlsx", "xls"],
    accept_multiple_files=True,
    help="Each row should represent one customer in one reporting period. Multiple files are combined before analysis.",
)

def read_upload(uploaded):
    suffix = Path(uploaded.name).suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(uploaded)
    return pd.read_excel(uploaded)

if not files:
    st.markdown("#### Required data structure")
    st.write("Minimum fields: a stable pseudonymous customer key and a reporting date. An explicit 0/1 exit status is optional but required for churn-rate calculations.")
    template = pd.DataFrame({
        "CustomerKey": ["CUST_001", "CUST_002", "CUST_001", "CUST_002"],
        "ReportingPeriod": ["2024-12-31", "2024-12-31", "2025-12-31", "2025-12-31"],
        "Exited": [0, 1, 0, 0],
        "Geography": ["North", "South", "North", "South"],
        "NumOfProducts": [2, 1, 2, 2],
        "IsActiveMember": [1, 0, 1, 1],
    })
    st.dataframe(template, use_container_width=True, hide_index=True)
    st.download_button(
        "Download CSV template",
        template.to_csv(index=False).encode("utf-8-sig"),
        file_name="european_bank_multi_year_template.csv",
        mime="text/csv",
    )
    st.stop()

try:
    uploaded_frames = [read_upload(file) for file in files]
    data = pd.concat(uploaded_frames, ignore_index=True, sort=False)
except Exception as exc:
    st.error(f"Could not read uploaded file(s): {exc}")
    st.stop()

if data.empty or len(data.columns) < 2:
    st.error("The uploaded file is empty or does not contain enough columns.")
    st.stop()

st.success(f"Loaded {len(files)} file(s), {len(data):,} rows and {len(data.columns)} columns.")
st.caption("Preview is limited to the first 10 rows. Customer keys and columns that look like direct identifiers are masked in the preview; aggregate downloads never include customer-level rows.")
columns = data.columns.tolist()
preview = data.head(10).copy()
sensitive_tokens = (
    "customerkey", "customerid", "clientid", "clientkey", "customeridentifier",
    "firstname", "lastname", "fullname", "surname", "email", "phone", "mobile",
    "accountnumber", "accountno", "cardnumber", "cardno", "passport", "address",
)
for column in preview.columns:
    normalized = "".join(ch for ch in str(column).strip().lower() if ch.isalnum())
    if any(token in normalized for token in sensitive_tokens):
        preview[column] = "[masked]"
st.dataframe(preview, use_container_width=True, hide_index=True)

def guess(options):
    lowered = {str(c).strip().lower().replace(" ", "").replace("_", ""): c for c in columns}
    for option in options:
        key = option.lower().replace(" ", "").replace("_", "")
        if key in lowered:
            return lowered[key]
    return columns[0]

st.subheader("2 · Map your columns")
c1, c2, c3 = st.columns(3)
with c1:
    customer_col = st.selectbox(
        "Customer key (required)",
        columns,
        index=columns.index(guess(["CustomerKey", "CustomerId", "ClientId", "Customer ID", "ClientKey"])),
    )
with c2:
    period_col = st.selectbox(
        "Reporting period/date (required)",
        columns,
        index=columns.index(guess(["ReportingPeriod", "SnapshotDate", "ReportDate", "Period", "Date", "Year"])),
    )
with c3:
    exit_options = ["Not available — skip churn rate"] + columns
    exit_guess = guess(["Exited", "Churn", "ExitFlag", "Churned", "IsExited"])
    exit_default = exit_options.index(exit_guess) if exit_guess in exit_options else 0
    exit_choice = st.selectbox("Exit status (optional, 0=retained, 1=exited)", exit_options, index=exit_default)

if st.button("Validate data & generate multi-year analysis", type="primary", use_container_width=True):
    try:
        periods, transitions, summary = analyse_uploaded_periods(
            data,
            customer_id=customer_col,
            reporting_period=period_col,
            exited=None if exit_choice.startswith("Not available") else exit_choice,
            start_year=2024,
            end_year=2026,
        )
        st.session_state["multi_year_periods"] = periods
        st.session_state["multi_year_transitions"] = transitions
        st.session_state["multi_year_summary"] = summary
        st.session_state["multi_year_source_name"] = ", ".join(file.name for file in files)
        st.session_state["multi_year_error"] = None
    except Exception as exc:
        st.session_state["multi_year_error"] = str(exc)

if st.session_state.get("multi_year_error"):
    st.error(st.session_state["multi_year_error"])

if "multi_year_periods" in st.session_state and st.session_state.get("multi_year_error") is None:
    periods = st.session_state["multi_year_periods"]
    transitions = st.session_state["multi_year_transitions"]
    summary = st.session_state["multi_year_summary"]

    st.divider()
    st.subheader("3 · Multi-year analytical results")
    metric_cols = st.columns(4)
    metric_cols[0].metric("Unique customers", f"{summary['unique_customers']:,}")
    metric_cols[1].metric("Reporting periods", f"{summary['reporting_periods']:,}")
    metric_cols[2].metric("Rows analysed", f"{summary['analysed_rows']:,}")
    metric_cols[3].metric("Years detected", ", ".join(map(str, summary["years"])))
    st.caption(
        f"Coverage: {summary['first_period']} to {summary['last_period']} · "
        f"Rows outside 2024–2026 excluded: {summary['excluded_out_of_range_rows']:,}"
    )

    if "Observed churn (%)" in periods.columns:
        yearly = periods.groupby("Year", as_index=False).agg(
            **{
                "Customer-period observations": ("Customers observed", "sum"),
                "Average period churn (%)": ("Observed churn (%)", "mean"),
                "Average period retention (%)": ("Observed retention (%)", "mean"),
                "Reporting periods": ("Reporting period", "count"),
            }
        )
        fig = px.line(
            yearly, x="Year", y=["Average period churn (%)", "Average period retention (%)"],
            markers=True, title="Average observed period churn and retention by year",
            template="plotly_dark",
        )
        st.plotly_chart(apply_plotly_theme(fig), use_container_width=True)
        st.dataframe(yearly, use_container_width=True, hide_index=True)
    else:
        st.warning(
            "No explicit 0/1 exit status was mapped. Churn rates are intentionally not calculated. "
            "Repeat-customer presence across reporting periods is still available below."
        )

    fig2 = px.line(
        transitions, x="To period", y="Repeat-customer retention (%)",
        markers=True, title="Repeat-customer retention between consecutive snapshots",
        template="plotly_dark",
    )
    st.plotly_chart(apply_plotly_theme(fig2), use_container_width=True)
    st.caption(
        "Repeat-customer retention means customers from one snapshot who appear in the next snapshot. "
        "A customer absent from a later file is not automatically classified as churned."
    )

    st.markdown("#### Period-wise results")
    st.dataframe(periods, use_container_width=True, hide_index=True)
    st.markdown("#### Snapshot-to-snapshot transitions")
    st.dataframe(transitions, use_container_width=True, hide_index=True)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        periods.to_excel(writer, sheet_name="Period Results", index=False)
        transitions.to_excel(writer, sheet_name="Repeat Retention", index=False)
    st.download_button(
        "Download complete analysis · Excel",
        output.getvalue(),
        file_name="european_bank_multi_year_analysis.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )
    st.download_button(
        "Download period results · CSV",
        periods.to_csv(index=False).encode("utf-8-sig"),
        file_name="european_bank_period_results.csv",
        mime="text/csv",
    )
    st.download_button(
        "Download transition results · CSV",
        transitions.to_csv(index=False).encode("utf-8-sig"),
        file_name="european_bank_repeat_retention.csv",
        mime="text/csv",
    )
    st.caption("Aggregate outputs only. No customer-level identifiers are included in downloadable results.")
