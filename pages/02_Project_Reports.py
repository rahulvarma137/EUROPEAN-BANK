"""Project research, methodology and evidence report page."""
from __future__ import annotations

import io
import re
import zipfile

import pandas as pd
import streamlit as st

from src.research_intelligence import render_research_intelligence
from src.theme import apply_theme

st.set_page_config(
    page_title="European Bank | Project Reports",
    page_icon="📑",
    layout="wide",
)
apply_theme()

nav_left, nav_portfolio, nav_customer, nav_reports, nav_status = st.columns([2.15, 1, 1.25, 1, 1.2])
with nav_left:
    st.markdown(
        '<div class="eb-bankbar"><div><div class="eb-bankbar-brand">EUROPEAN BANK</div><div class="eb-bankbar-sub">PRIVATE BANKING · INTELLIGENCE DIVISION</div></div><div class="eb-bankbar-status">RESEARCH OFFICE<br><strong>METHOD & EVIDENCE</strong></div></div>',
        unsafe_allow_html=True,
    )
with nav_portfolio:
    st.page_link("app.py", label="Portfolio", icon=":material/account_balance:")
with nav_customer:
    st.page_link("pages/03_Customer_360.py", label="Customer 360", icon=":material/person_search:")
with nav_reports:
    st.page_link("pages/02_Project_Reports.py", label="Reports", icon=":material/description:")
with nav_status:
    st.caption("PROJECT DOCUMENTATION")

st.markdown(
    """
    <div class="eb-hero">
      <div class="eb-eyebrow">EUROPEAN BANK · PROJECT DOCUMENTATION</div>
      <div class="eb-brand">PROJECT REPORTS</div>
      <div class="eb-hero-title">Research, Methodology & Evidence</div>
      <div class="eb-hero-copy">Original project scope, completed analytical work, methods, validation and research evidence.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.info(
    "This area contains project instructions and detailed research documentation. "
    "The main Executive Intelligence dashboard is reserved for portfolio data, KPIs, "
    "charts, cohort summaries and privacy-safe data exports."
)

# Client-specific report snapshot is shared from the active Portfolio session.
report_period = st.session_state.get("eb_client_reporting_period", "2025")
current_report = st.session_state.get("eb_current_view_report")
if st.session_state.get("eb_client_analytics_data") is not None:
    st.markdown("### Client dataset report")
    st.caption(f"Reporting period detected from the uploaded file: {report_period}. These results are separate from the 2025 demo cohort.")
elif current_report:
    st.caption(f"Demo report · reporting period {report_period}")

if current_report:
    st.markdown("#### Current portfolio summary")
    for report_name, report_frame in current_report.items():
        with st.expander(report_name, expanded=(report_name == "Filtered KPIs")):
            st.dataframe(report_frame, width="stretch", hide_index=True)

    if st.session_state.get("eb_client_analytics_data") is not None:
        # Export only aggregate report tables; no customer-level rows or identifiers.
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            pd.DataFrame([
                {"Field": "Reporting period", "Value": report_period},
                {"Field": "Report scope", "Value": "Filtered client portfolio summary"},
                {"Field": "Privacy", "Value": "Aggregate-only; no customer identifiers"},
            ]).to_excel(writer, index=False, sheet_name="Report metadata")
            for report_name, report_frame in current_report.items():
                sheet_name = re.sub(r"[^A-Za-z0-9 ]", "", report_name)[:31] or "Summary"
                report_frame.to_excel(writer, index=False, sheet_name=sheet_name)
        st.download_button(
            "Download client report · Excel",
            data=excel_buffer.getvalue(),
            file_name=f"client_portfolio_report_{report_period.replace(' ', '_')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="client_portfolio_report_excel",
            width="stretch",
        )

        csv_bundle = io.BytesIO()
        with zipfile.ZipFile(csv_bundle, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for report_name, report_frame in current_report.items():
                safe_name = re.sub(r"[^A-Za-z0-9_-]", "_", report_name) or "summary"
                archive.writestr(f"{safe_name}.csv", report_frame.to_csv(index=False))
        st.download_button(
            "Download client report tables · ZIP",
            data=csv_bundle.getvalue(),
            file_name=f"client_portfolio_tables_{report_period.replace(' ', '_')}.zip",
            mime="application/zip",
            key="client_portfolio_report_zip",
            width="stretch",
        )

if st.session_state.get("eb_client_analytics_data") is not None:
    st.caption("The research and methodology sections below document the original 2025 demonstration project. They are reference material only; client-specific figures are shown in the separate summary above and are not mixed with demo metrics.")

render_research_intelligence()
