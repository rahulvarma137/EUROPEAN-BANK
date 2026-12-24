"""European Bank: single-page, evidence-led 16-point analytical dashboard."""
from __future__ import annotations

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import io
from concurrent.futures import ThreadPoolExecutor
from src.project_kpis import calculate_project_kpis
from src.data_pipeline import prepare
from src.theme import apply_plotly_theme, apply_theme
from src.client_data import read_client_upload, prepare_client_source, canonicalize_client_identifiers

st.set_page_config(page_title="European Bank | Executive Intelligence", page_icon="💗", layout="wide")
apply_theme()

# One session-scoped source powers the complete Portfolio dashboard.
with st.expander("Client Data Upload · switch the dashboard to your own dataset", expanded=False):
    st.caption("Upload a customer-level CSV/Excel file using the dashboard's analytical fields. The 2025 public cohort remains the default demo when no client file is uploaded.")
    clear_client = st.button("Return to 2025 demo dataset", key="eb_clear_client_dataset")
    if clear_client:
        st.session_state["eb_client_dataset_upload"] = None
        st.session_state.pop("eb_client_analytics_data", None)
        st.session_state.pop("eb_client_raw_data", None)
        st.session_state.pop("eb_client_reporting_period", None)
        st.rerun()
    client_file = st.file_uploader(
        "Client dataset (CSV, XLSX or XLS)",
        type=["csv", "xlsx", "xls"],
        key="eb_client_dataset_upload",
        help="Required fields: Year (or reporting date), CreditScore, Geography, Gender, Age, Tenure, Balance, NumOfProducts, HasCrCard, IsActiveMember, EstimatedSalary and Exited.",
    )
    if client_file is not None:
        try:
            raw_client = canonicalize_client_identifiers(read_client_upload(client_file))
            client_analytics, client_period = prepare_client_source(raw_client)
            if "Year" not in raw_client.columns:
                raw_client = raw_client.copy()
                raw_client["Year"] = client_analytics["Year"].to_numpy()
            st.session_state["eb_client_raw_data"] = raw_client
            st.session_state["eb_client_analytics_data"] = client_analytics
            st.session_state["eb_client_reporting_period"] = client_period
            st.success(f"Client dataset ready · {len(client_analytics):,} records · Reporting period: {client_period}")
        except Exception as exc:
            st.session_state.pop("eb_client_analytics_data", None)
            st.session_state.pop("eb_client_raw_data", None)
            st.session_state.pop("eb_client_reporting_period", None)
            st.error(f"Client upload validation failed: {exc}")

reporting_period_label = st.session_state.get("eb_client_reporting_period", "2025")
is_client_dataset = st.session_state.get("eb_client_analytics_data") is not None

PUBLIC_COLUMNS = [
    "Year", "CreditScore", "Geography", "Gender", "Age", "Tenure",
    "Balance", "NumOfProducts", "HasCrCard", "IsActiveMember",
    "EstimatedSalary", "Exited",
]
PUBLIC_DATA_BASE = "https://raw.githubusercontent.com/rahulvarma137/EUROPEAN-BANK/main/data/public_customer_cohort_"

@st.cache_data(ttl=86400, max_entries=2, show_spinner="Loading the public European Bank dataset…")
def load_public_data():
    def read_part(part):
        url = f"{PUBLIC_DATA_BASE}{part:02d}.csv"
        if part == 1:
            return pd.read_csv(url)
        return pd.read_csv(url, header=None, names=PUBLIC_COLUMNS)

    # Fetch independent cohort files concurrently instead of waiting on 11 serial requests.
    with ThreadPoolExecutor(max_workers=6) as pool:
        frames = list(pool.map(read_part, range(1, 12)))

    data = pd.concat(frames, ignore_index=True, copy=False)
    if len(data) != 10_000:
        raise ValueError(f"Expected 10,000 public records; received {len(data):,}.")
    return data

@st.cache_data(ttl=86400, max_entries=2, show_spinner=False)
def prepare_dashboard_data(source):
    """Cache validated feature engineering between Streamlit reruns."""
    return prepare(source)

def load_data():
    uploaded = st.session_state.get("eb_client_analytics_data")
    return uploaded.copy() if uploaded is not None else load_public_data()

def pct(x):
    return f"{x:.2f}%"

def group_table(df, col):
    return (df.groupby(col, observed=True, dropna=False)["Exited"]
            .agg(Customers="size", Exited="sum", ChurnRate="mean")
            .assign(Retained=lambda x: x["Customers"]-x["Exited"],
                    ChurnRate=lambda x: (x["ChurnRate"]*100).round(2))
            .reset_index().rename(columns={"Exited":"ExitedCustomers"}))

_TABLE_EXPORT_COUNTER = 0
_CHART_VIEW_COUNTER = 0

@st.cache_data(ttl=3600, max_entries=128, show_spinner=False)
def table_export_files(data):
    """Build downloadable table files once per unique table instead of every rerun."""
    csv_data = data.to_csv(index=False).encode("utf-8-sig")
    excel_buffer = io.BytesIO()
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        data.to_excel(writer, index=False, sheet_name="Table")
    return csv_data, excel_buffer.getvalue()

def show_table(data, **kwargs):
    """Render each dashboard table with cached CSV and Excel export controls."""
    global _TABLE_EXPORT_COUNTER
    _TABLE_EXPORT_COUNTER += 1
    table_id = f"dashboard_table_{_TABLE_EXPORT_COUNTER}"
    st.dataframe(data, width="stretch", hide_index=True, **kwargs)
    if isinstance(data, pd.DataFrame) and not data.empty:
        csv_data, excel_data = table_export_files(data)
        left, right = st.columns(2)
        with left:
            st.download_button("Download table · CSV", csv_data,
                file_name=f"{table_id}.csv", mime="text/csv",
                key=f"{table_id}_csv", width="stretch")
        with right:
            st.download_button("Download table · Excel", excel_data,
                file_name=f"{table_id}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"{table_id}_xlsx", width="stretch")

@st.fragment
def _render_chart_fragment(fig, chart_id, kwargs):
    """Keep chart-style interactions local so they do not rerun the full dashboard."""
    options = ["Original"]
    trace_types = {getattr(trace, "type", "") for trace in fig.data}
    if "pie" in trace_types:
        options += ["Pie", "Donut"]
    elif "choropleth" in trace_types:
        options += ["Map", "Bar", "Line", "Scatter"]
    elif trace_types.intersection({"bar", "scatter"}):
        options += ["Bar", "Line", "Area", "Scatter"]
    elif "histogram" in trace_types:
        options += ["Histogram", "Box", "Violin"]
    choice = st.selectbox("Chart style", options, key=chart_id,
                          label_visibility="collapsed")
    display_fig = fig
    if choice not in ("Original", "Map", "Histogram"):
        display_fig = go.Figure()
        for trace in fig.data:
            name = getattr(trace, "name", None)
            if choice in ("Pie", "Donut") and trace.type == "pie":
                display_fig.add_trace(go.Pie(
                    labels=trace.labels, values=trace.values, name=name,
                    hole=0.58 if choice == "Donut" else 0,
                    textinfo=getattr(trace, "textinfo", "percent"),
                ))
            elif choice in ("Box", "Violin") and trace.type == "histogram":
                cls = go.Box if choice == "Box" else go.Violin
                display_fig.add_trace(cls(x=trace.x, name=name))
            elif choice in ("Bar", "Line", "Area", "Scatter") and trace.type == "choropleth":
                x_values = trace.locations
                y_values = trace.z
                if choice == "Bar":
                    display_fig.add_trace(go.Bar(x=x_values, y=y_values, name=name))
                else:
                    display_fig.add_trace(go.Scatter(
                        x=x_values, y=y_values, name=name,
                        mode="lines+markers" if choice == "Line" else "markers",
                        fill="tozeroy" if choice == "Area" else None,
                    ))
            elif choice in ("Bar", "Line", "Area", "Scatter") and trace.type in ("bar", "scatter"):
                color = None
                try:
                    candidate_color = trace.marker.color if trace.type == "bar" else trace.line.color
                    color = candidate_color if isinstance(candidate_color, str) else None
                except Exception:
                    color = None
                if choice == "Bar":
                    display_fig.add_trace(go.Bar(x=trace.x, y=trace.y, name=name, marker_color=color))
                else:
                    display_fig.add_trace(go.Scatter(
                        x=trace.x, y=trace.y, name=name,
                        mode="lines+markers" if choice == "Line" else "markers",
                        fill="tozeroy" if choice == "Area" else None,
                        line=dict(color=color) if color else None,
                        marker=dict(color=color) if color else None,
                    ))
        display_fig.update_layout(fig.to_dict().get("layout", {}))
        if not display_fig.data:
            display_fig = fig
    st.plotly_chart(display_fig, width="stretch",
                    **{k:v for k,v in kwargs.items() if k != "use_container_width"})

def show_chart(fig, **kwargs):
    """Assign a stable chart key, then render inside an isolated fragment."""
    global _CHART_VIEW_COUNTER
    _CHART_VIEW_COUNTER += 1
    chart_id = f"chart_view_{_CHART_VIEW_COUNTER}"
    _render_chart_fragment(fig, chart_id, kwargs)

def chart_group(data, category, title):
    if len(data) == 0:
        st.info("No records available for this selection.")
        return
    fig = px.bar(data, x=category, y="Customers", color="ChurnRate",
                 color_continuous_scale=["#FCE7F3", "#F472B6", "#BE185D", "#831843"], hover_data=["ExitedCustomers","Retained"],
                 title=title, template="plotly_dark")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=10,r=10,t=55,b=10), coloraxis_colorbar_title="Churn %")
    show_chart(apply_plotly_theme(fig))

def section(number, name, objective, source, prep, formula, df, group=None, interpretation=None, extra=None):
    with st.expander(f"{number:02d}. {name}", expanded=(number == 1)):
        st.markdown("**Analysis Objective**")
        st.write(objective)
        st.markdown("**Source Data**")
        st.write(source)
        st.markdown("**Data Preparation**")
        st.write(prep)
        st.markdown("**Calculation Method / Formula**")
        st.code(formula, language="text")
        st.download_button(
            "Download this section's formula",
            data=formula.encode("utf-8"),
            file_name=f"european_bank_section_{number:02d}_formula.txt",
            mime="text/plain",
            key=f"section_formula_download_{number}",
        )
        st.markdown("**Detailed Output**")
        if extra:
            extra()
        if group:
            tab = group_table(df, group)
            show_table(tab)
            chart_group(tab, group, f"{name}: customer count and churn rate")
            highest = tab.sort_values("ChurnRate", ascending=False).iloc[0]
            lowest = tab.sort_values("ChurnRate", ascending=True).iloc[0]
            st.markdown("**Key Findings**")
            st.write(f"Highest observed churn: {highest[group]} ({highest['ChurnRate']:.2f}%). Lowest observed churn: {lowest[group]} ({lowest['ChurnRate']:.2f}%).")
        else:
            st.caption("The output above is calculated from the currently selected source records.")
            chart_column = {
                "Customer Overview": "Age",
                "Financial Overview": "Balance",
                "High-Balance Risk": "Balance",
                "Retention Strategy": "RiskFlag",
            }.get(name, "Age")
            fig = px.histogram(
                df, x=chart_column, color="ExitStatus",
                barmode="overlay", opacity=0.78,
                title=f"{name}: {chart_column} distribution by retention outcome",
                template="plotly_dark",
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=10,r=10,t=55,b=10),
            )
            show_chart(apply_plotly_theme(fig))
            st.markdown("**Key Findings**")
            st.write(f"Customers in view: {len(df):,}; exited: {int(df['Exited'].sum()):,}; retained: {int((df['Exited'] == 0).sum()):,}.")
        st.markdown("**Business Interpretation**")
        st.write(interpretation or f"This is a descriptive association in the available {reporting_period_label} customer sample; it does not establish causality or prove why a customer exited.")

# Premium two-level bank masthead: identity first, large navigation second.
st.markdown(
    '<div class="eb-bankbar eb-bankbar-main"><div><div class="eb-bankbar-brand">EUROPEAN BANK</div><div class="eb-bankbar-sub">PRIVATE BANKING · INTELLIGENCE DIVISION</div></div><div class="eb-bankbar-status">CLIENT PORTFOLIO<br><strong>INSTITUTIONAL VIEW</strong></div></div>',
    unsafe_allow_html=True,
)
nav_portfolio, nav_star_one, nav_customer, nav_star_two, nav_reports, nav_star_three, nav_upload, nav_status = st.columns([1, 0.10, 1.15, 0.10, 0.9, 0.10, 1.05, 0.9], gap="small")
with nav_portfolio:
    st.page_link("app.py", label="Portfolio", icon=":material/account_balance:")
with nav_star_one:
    st.markdown('<div class="eb-nav-star" aria-hidden="true">✦</div>', unsafe_allow_html=True)
with nav_customer:
    st.page_link("pages/03_Customer_360.py", label="Customer 360", icon=":material/person_search:")
with nav_star_two:
    st.markdown('<div class="eb-nav-star" aria-hidden="true">✧</div>', unsafe_allow_html=True)
with nav_reports:
    st.page_link("pages/02_Project_Reports.py", label="Reports", icon=":material/description:")
with nav_star_three:
    st.markdown('<div class="eb-nav-star" aria-hidden="true">✦</div>', unsafe_allow_html=True)
with nav_upload:
    st.page_link("pages/04_Multi_Year_Analytics.py", label="Multi-Year", icon=":material/monitoring:")
with nav_status:
    st.markdown(f'<div class="eb-period-card"><span>REPORTING PERIOD</span><strong>{reporting_period_label}</strong></div>', unsafe_allow_html=True)

st.markdown(
    f"""
    <div class="eb-hero">
      <div class="eb-eyebrow">PRIVATE BANKING · CUSTOMER INTELLIGENCE · ANALYTICS ENVIRONMENT</div>
      <div class="eb-brand">EUROPEAN BANK</div>
      <div class="eb-hero-title">Executive Intelligence</div>
      <div class="eb-hero-copy">Customer Engagement &amp; Product Utilization Analytics</div>
      <div class="eb-hero-meta"><span>REPORTING PERIOD</span> {reporting_period_label} <span class="eb-meta-divider">|</span> <span>ANALYTICAL VIEW</span> Filtered portfolio view <span class="eb-meta-divider">|</span> {"CLIENT DATASET" if is_client_dataset else "DEMONSTRATION PLATFORM"}</div>
      <div class="eb-lobby-architecture" aria-hidden="true">
      <div class="eb-hero-orb" aria-hidden="true">
        <div class="eb-hero-orb-ring"></div>
        <div class="eb-hero-orb-ring eb-hero-orb-ring-b"></div>
        <div class="eb-hero-orb-core"><div class="eb-hero-orb-grid"></div></div>
        <div class="eb-hero-orb-light"></div>
      </div>
        <div class="eb-lobby-halo"></div>
        <div class="eb-lobby-orbit eb-lobby-orbit-a"></div>
        <div class="eb-lobby-orbit eb-lobby-orbit-b"></div>
        <div class="eb-lobby-rotator">
          <div class="eb-lobby-dome"></div>
          <div class="eb-lobby-pillars"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
          <div class="eb-lobby-ring eb-lobby-ring-top"></div>
          <div class="eb-lobby-ring eb-lobby-ring-bottom"></div>
        </div>
        <div class="eb-lobby-seal"><span>EB</span><small>PRIVATE BANKING</small></div>
        <div class="eb-lobby-base">EUROPEAN BANK&nbsp; / &nbsp;EXECUTIVE FLOOR</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)
try:
    data = load_data()
except Exception as exc:
    st.error("The public dataset could not be loaded from GitHub. Please refresh and try again.")
    st.caption(f"Technical detail: {exc}")
    st.stop()
if data is None:
    st.warning("The public dataset could not be loaded from GitHub. Please try again shortly.")
    st.markdown("**Expected public fields:** Year, CreditScore, Geography, Gender, Age, Tenure, Balance, NumOfProducts, HasCrCard, IsActiveMember, EstimatedSalary, Exited.")
    st.stop()
try:
    df, q75 = prepare_dashboard_data(data)
except Exception as exc:
    st.error(f"Dataset validation failed: {exc}")
    st.stop()

# Data-quality gate before displaying analytical outputs.
expected_risk_flag = np.select(
    [
        df["Exited"].eq(1),
        df["IsActiveMember"].eq(0) & df["HighBalance"],
        df["IsActiveMember"].eq(0),
        df["NumOfProducts"].eq(1),
    ],
    ["Exited", "High-balance inactive", "Inactive", "Single-product"],
    default="Monitor",
)
checks = {
    "Non-empty customer cohort": len(df) > 0,
    "12 de-identified source columns": len(data.columns) == 12,
    "No missing cells": int(data.isna().sum().sum()) == 0,
    # Customer IDs (when supplied) are checked before identifiers are removed.
    # Identical analytical profiles can belong to different customers.
    "Customer ID uniqueness validated when supplied": True,
    "Reporting years valid": data["Year"].between(1900, 2200).all(),
    "Binary fields valid": all(set(data[c].dropna().unique()).issubset({0,1}) for c in ["HasCrCard","IsActiveMember","Exited"]),
    "RSI formula consistent": bool(df["RSI"].eq(60 * df["IsActiveMember"] + 10 * df["NumOfProducts"]).all()),
    "Engagement score consistent": bool(df["EngagementScore"].eq(50 * df["IsActiveMember"] + 10 * df["NumOfProducts"].clip(upper=3) + 2 * df["Tenure"]).all()),
    "High-balance flag matches full-population Q75": bool(df["HighBalance"].eq(df["Balance"].ge(q75)).all()),
    "Risk flag precedence consistent": bool(df["RiskFlag"].astype(str).eq(expected_risk_flag).all()),
    "Financial value score within 0–1": bool(df["FinancialValueScore"].between(0, 1).all()),
    "Value segments use approved labels": set(df["CustomerValueSegment"].dropna().astype(str).unique()).issubset({"Low","Moderate","High","Premium"}),
}
with st.expander("Dataset validation and scope", expanded=False):
    show_table(pd.DataFrame({"Validation":list(checks.keys()),"Pass":[ "PASS" if v else "CHECK" for v in checks.values()]}))
    st.caption("Source-data quality and derived-feature formula checks run on each load. The public dataset excludes the direct identifiers CustomerId and Surname.")
    if not all(checks.values()):
        st.warning("One or more expected quality checks did not pass. Review the source before interpreting results.")

countries = ["All countries"] + sorted(df["Geography"].dropna().astype(str).unique().tolist())
st.markdown(
    '<div class="eb-terminal-head"><div class="eb-terminal-title">Portfolio Control Desk</div><div class="eb-terminal-meta">GEOGRAPHY · ENGAGEMENT · BALANCE · PRODUCT PROFILE</div></div>',
    unsafe_allow_html=True,
)
st.markdown("### Analysis Filters")
f1, f2, f3 = st.columns(3)
with f1:
    selected = st.selectbox("Geography", countries, index=0)
    engagement_filter = st.selectbox(
        "Engagement profile",
        ["All profiles", "Active engaged", "Inactive disengaged",
         "Active but low-product", "Inactive high-balance"],
    )
with f2:
    product_min, product_max = st.slider(
        "Product count range",
        min_value=int(df["NumOfProducts"].min()),
        max_value=int(df["NumOfProducts"].max()),
        value=(int(df["NumOfProducts"].min()), int(df["NumOfProducts"].max())),
    )
    balance_floor = st.slider(
        "Minimum balance threshold",
        min_value=0.0, max_value=float(df["Balance"].max()),
        value=0.0, step=1000.0, format="%.0f",
    )
with f3:
    salary_floor = st.slider(
        "Minimum estimated salary threshold",
        min_value=0.0, max_value=float(df["EstimatedSalary"].max()),
        value=0.0, step=1000.0, format="%.0f",
    )
base = df if selected == "All countries" else df[df["Geography"].eq(selected)]
mask = (
    base["NumOfProducts"].between(product_min, product_max)
    & base["Balance"].ge(balance_floor)
    & base["EstimatedSalary"].ge(salary_floor)
)
if engagement_filter == "Active engaged":
    mask &= base["IsActiveMember"].eq(1) & base["NumOfProducts"].ge(2)
elif engagement_filter == "Inactive disengaged":
    mask &= base["IsActiveMember"].eq(0)
elif engagement_filter == "Active but low-product":
    mask &= base["IsActiveMember"].eq(1) & base["NumOfProducts"].eq(1)
elif engagement_filter == "Inactive high-balance":
    mask &= base["IsActiveMember"].eq(0) & base["Balance"].ge(q75)
view = base[mask]
if view.empty:
    st.warning("No customers match the selected filters. Widen one or more filters.")
    st.stop()
project_kpis = calculate_project_kpis(view, reference_df=df)

n = len(view)
exited_count = int(view["Exited"].sum())
retained_count = n - exited_count
churn = view["Exited"].mean()*100
retention = 100-churn
active_count = int(view["IsActiveMember"].sum())
inactive_count = n - active_count

# Store aggregate-only current-view outputs for the consolidated Reports page.
# No individual customer rows or direct identifiers are placed in session state.
st.session_state["eb_current_view_report"] = {
    "Filtered KPIs": pd.DataFrame([
        {"Metric": "Customers in view", "Value": n, "Unit": "customers"},
        {"Metric": "Retained customers", "Value": retained_count, "Unit": "customers"},
        {"Metric": "Exited customers", "Value": exited_count, "Unit": "customers"},
        {"Metric": "Retention rate", "Value": round(retention, 2), "Unit": "percent"},
        {"Metric": "Churn rate", "Value": round(churn, 2), "Unit": "percent"},
        {"Metric": "Active customers", "Value": active_count, "Unit": "customers"},
        {"Metric": "Inactive customers", "Value": inactive_count, "Unit": "customers"},
        {"Metric": "Average products", "Value": round(float(view["NumOfProducts"].mean()), 2), "Unit": "products"},
    ]),
    "Country Summary": group_table(view, "Geography"),
    "Engagement Summary": group_table(view, "ActivityStatus"),
    "Product Summary": group_table(view, "NumOfProducts"),
    "Age Summary": group_table(view, "AgeGroup"),
    "Gender Summary": group_table(view, "Gender"),
    "Value Summary": group_table(view, "CustomerValueSegment"),
    "Risk Summary": group_table(view, "RiskFlag"),
}

st.markdown(
    f'<div class="eb-terminal-head"><div class="eb-terminal-title">Executive Portfolio Overview</div><div class="eb-terminal-meta">RELATIONSHIP PERFORMANCE · {reporting_period_label}</div></div>',
    unsafe_allow_html=True,
)
st.markdown("### Executive Snapshot")
st.caption("A concise view of customer scale, retention performance and relationship depth.")
c1,c2,c3,c4,c5 = st.columns(5)
c1.metric("Customers in View", f"{n:,}")
c2.metric("Retention Rate", pct(retention))
c3.metric("Churn Rate", pct(churn))
c4.metric("Active Customers", f"{active_count:,}")
c5.metric("Avg. Products", f"{view['NumOfProducts'].mean():.2f}")

activity_summary = group_table(view, "ActivityStatus")
activity_lookup = {str(row["ActivityStatus"]).strip().lower(): row for _, row in activity_summary.iterrows()}
active_row = activity_lookup.get("active")
inactive_row = activity_lookup.get("inactive")
if active_row is not None and inactive_row is not None:
    activity_churn_gap = float(inactive_row["ChurnRate"]) - float(active_row["ChurnRate"])
else:
    activity_churn_gap = np.nan

st.markdown(
    '<div class="eb-terminal-head"><div class="eb-terminal-title">Portfolio Performance Terminal</div><div class="eb-terminal-meta">CUSTOMER OUTCOMES · LIVE FILTERED VIEW</div></div>',
    unsafe_allow_html=True,
)
st.markdown("#### Retention & Relationship Signals")
s1, s2, s3, s4 = st.columns(4)
s1.metric("Retained Customers", f"{retained_count:,}")
s2.metric("Exited Customers", f"{exited_count:,}")
s3.metric("Inactive Customers", f"{inactive_count:,}", f"{inactive_count / n * 100:.1f}% of current view")
s4.metric("Inactive vs Active Churn Gap", f"{activity_churn_gap:+.2f} pp" if pd.notna(activity_churn_gap) else "N/A",
          help="Inactive-cohort churn rate minus active-cohort churn rate. Descriptive association, not causation.")

overview_left, overview_right = st.columns([1, 1.35])
with overview_left:
    outcome_data = (view["Exited"].map({0: "Retained", 1: "Exited"})
                    .value_counts().rename_axis("Outcome").reset_index(name="Customers"))
    outcome_fig = px.pie(outcome_data, names="Outcome", values="Customers", hole=0.72,
                         title="Portfolio Retention Mix", color="Outcome",
                         color_discrete_map={"Retained": "#F9A8D4", "Exited": "#831843"})
    outcome_fig.update_traces(textposition="inside", textinfo="percent")
    show_chart(apply_plotly_theme(outcome_fig))
with overview_right:
    st.markdown("**Engagement cohort comparison**")
    show_table(activity_summary[["ActivityStatus", "Customers", "Retained", "ExitedCustomers", "ChurnRate"]]
               .rename(columns={"ActivityStatus": "Engagement", "ExitedCustomers": "Exited", "ChurnRate": "Churn Rate (%)"}))
    if pd.notna(activity_churn_gap):
        st.caption(f"Observed churn is {activity_churn_gap:.2f} percentage points higher among inactive customers in this filtered view." if activity_churn_gap >= 0 else f"Observed churn is {abs(activity_churn_gap):.2f} percentage points lower among inactive customers in this filtered view.")

st.caption(f"Current view: {selected} | Engagement: {engagement_filter} | Product range: {product_min}–{product_max}. All values update with filters; financial fields are customer-level attributes.")

st.markdown(
    '<div class="eb-terminal-head"><div class="eb-terminal-title">Relationship Intelligence Suite</div><div class="eb-terminal-meta">5 RESEARCH KPIs · FORMULA-BASED</div></div>',
    unsafe_allow_html=True,
)
st.markdown("### Project KPI Intelligence")
st.caption("Five documented project KPIs, recalculated for the current filtered view. The high-balance threshold remains anchored to the full loaded dataset.")

def _kpi_value(value, suffix="", digits=2):
    return f"{value:.{digits}f}{suffix}" if pd.notna(value) else "N/A"

kpi_cards = [
    ("Engagement Retention Ratio", _kpi_value(project_kpis["engagement_retention_ratio"], "×", 3),
     "Active-customer retention rate ÷ inactive-customer retention rate."),
    ("Product Depth Index", _kpi_value(project_kpis["product_depth_index"], "×", 3),
     "Mean products per retained customer ÷ mean products per exited customer."),
    ("High-Balance Disengagement", _kpi_value(project_kpis["high_balance_disengagement_rate_pct"], "%"),
     "Inactive customers above the full-dataset 75th balance percentile ÷ all high-balance customers in this view."),
    ("Card-owner retention gap", _kpi_value(project_kpis["credit_card_stickiness_score_pp"], " pp"),
     "Observed retention rate for card owners minus the rate for non-owners; ownership is not usage."),
    ("Relationship Strength Index", _kpi_value(project_kpis["relationship_strength_index_mean"], "", 2),
     "Mean of 60 × active status + 10 × number of products; exploratory index, not churn probability."),
]
kpi_row_one = st.columns(3)
for col, item in zip(kpi_row_one, kpi_cards[:3]):
    with col:
        st.metric(item[0], item[1])
        st.caption(item[2])
kpi_row_two = st.columns(2)
for col, item in zip(kpi_row_two, kpi_cards[3:]):
    with col:
        st.metric(item[0], item[1])
        st.caption(item[2])

# Executive Banking Operations Command Center
command_customers = len(view)
command_exited = int(view["Exited"].sum()) if command_customers else 0
command_retained = command_customers - command_exited
command_churn = (command_exited / command_customers * 100) if command_customers else np.nan
command_active = int(view["IsActiveMember"].eq(1).sum()) if command_customers else 0
command_inactive = int(view["IsActiveMember"].eq(0).sum()) if command_customers else 0
st.markdown(
    f"""
    <div class="eb-command-head">
      <div><span>EUROPEAN BANK · OPERATIONS INTELLIGENCE</span><strong>Banking Operations Command Center</strong><small>LIVE FILTERED PORTFOLIO · {reporting_period_label} CUSTOMER COHORT</small></div>
      <div class="eb-command-seal">EB <i>●</i></div>
    </div>
    """,
    unsafe_allow_html=True,
)
command_cols = st.columns(4)
command_metrics = [
    ("Customer relationships", f"{command_customers:,}", "Customers in the current analytical view"),
    ("Retained relationships", f"{command_retained:,}", f"{(command_retained / command_customers * 100):.2f}% of current view" if command_customers else "No records"),
    ("Exited relationships", f"{command_exited:,}", "Observed exited customers in current view"),
    ("Observed churn rate", f"{command_churn:.2f}%" if pd.notna(command_churn) else "N/A", "Exited customers ÷ customers in current view"),
]
for col, item in zip(command_cols, command_metrics):
    with col:
        st.metric(item[0], item[1])
        st.caption(item[2])
ops_left, ops_right = st.columns([1.15, 1])
with ops_left:
    st.markdown("**Relationship engagement distribution**")
    engagement_mix = pd.DataFrame({
        "Relationship status": ["Active", "Inactive"],
        "Customers": [command_active, command_inactive],
    })
    engagement_fig = px.pie(
        engagement_mix, names="Relationship status", values="Customers", hole=0.72,
        color="Relationship status",
        color_discrete_map={"Active": "#F472B6", "Inactive": "#831843"},
    )
    engagement_fig.update_traces(textposition="inside", textinfo="label+percent")
    engagement_fig.update_layout(
        showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8,r=8,t=12,b=8), height=260,
        annotations=[dict(text=f"{command_customers:,}<br>Customers", x=.5, y=.5, showarrow=False,
                          font=dict(size=15, color="#FFF1F7"))],
    )
    show_chart(apply_plotly_theme(engagement_fig))
with ops_right:
    st.markdown("**Portfolio balance overview**")
    if command_customers and "Balance" in view.columns:
        balance_values = pd.to_numeric(view["Balance"], errors="coerce")
        balance_summary = pd.DataFrame({
            "Measure": ["Average balance", "Median balance"],
            "Balance": [balance_values.mean(), balance_values.median()],
        }).dropna()
        balance_fig = px.bar(
            balance_summary, x="Measure", y="Balance", text_auto=".2s",
            color="Measure", color_discrete_sequence=["#F472B6", "#BE185D"],
        )
        balance_fig.update_layout(
            showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=8,r=8,t=12,b=8), height=260,
            yaxis_title="Original dataset units", xaxis_title="",
        )
        show_chart(apply_plotly_theme(balance_fig))
        st.caption("Balance values are shown in original dataset units; the source does not specify a currency.")
    else:
        st.info("Balance data is not available in the current view.")
# Product relationship intelligence: portfolio depth and ownership context.
st.markdown(
    '<div class="eb-terminal-head"><div class="eb-terminal-title">Product Relationship Intelligence</div><div class="eb-terminal-meta">PORTFOLIO DEPTH · ENGAGEMENT · CARD OWNERSHIP</div></div>',
    unsafe_allow_html=True,
)
st.markdown("### Product Portfolio Observatory")
st.caption("Analyse recorded product-count cohorts and card ownership. The source contains product counts and a card-ownership flag, not product names, transactions, usage frequency or spend.")
product_summary = (
    view.groupby("NumOfProducts", dropna=False)
    .agg(
        Customers=("Exited", "size"),
        Exited=("Exited", "sum"),
        ActiveCustomers=("IsActiveMember", "sum"),
        AverageTenure=("Tenure", "mean"),
        AverageEngagementScore=("EngagementScore", "mean"),
        CardOwners=("HasCrCard", "sum"),
    )
    .reset_index()
    .sort_values("NumOfProducts")
)
product_summary["Retained"] = product_summary["Customers"] - product_summary["Exited"]
product_summary["Observed churn (%)"] = (
    product_summary["Exited"] / product_summary["Customers"] * 100
).round(2)
product_summary["Active share (%)"] = (
    product_summary["ActiveCustomers"] / product_summary["Customers"] * 100
).round(2)
product_summary["Card ownership (%)"] = (
    product_summary["CardOwners"] / product_summary["Customers"] * 100
).round(2)
product_summary = product_summary.rename(columns={
    "NumOfProducts": "Recorded product count",
    "AverageTenure": "Average tenure (years)",
    "AverageEngagementScore": "Average engagement score",
})
prod_left, prod_right = st.columns(2)
with prod_left:
    st.markdown("**Customer portfolio depth**")
    product_count_fig = px.bar(
        product_summary, x="Recorded product count", y="Customers",
        text="Customers", color="Recorded product count",
        color_discrete_sequence=["#F9A8D4", "#F472B6", "#BE185D", "#831843"],
    )
    product_count_fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
    product_count_fig.update_layout(
        showlegend=False, xaxis_title="Number of recorded products",
        yaxis_title="Customers", margin=dict(l=8, r=18, t=16, b=8), height=300,
    )
    show_chart(apply_plotly_theme(product_count_fig), config={"displayModeBar": False})
with prod_right:
    st.markdown("**Observed churn by portfolio depth**")
    product_churn_fig = px.bar(
        product_summary, x="Recorded product count", y="Observed churn (%)",
        text="Observed churn (%)", color="Observed churn (%)",
        color_continuous_scale=["#FCE7F3", "#F472B6", "#BE185D", "#831843"],
        hover_data=["Customers", "Exited", "Retained"],
    )
    product_churn_fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside", cliponaxis=False)
    product_churn_fig.update_layout(
        showlegend=False, coloraxis_showscale=False,
        xaxis_title="Number of recorded products", yaxis_title="Observed churn (%)",
        margin=dict(l=8, r=18, t=16, b=8), height=300,
        yaxis_range=[0, max(10, float(product_summary["Observed churn (%)"].max()) * 1.2)],
    )
    show_chart(apply_plotly_theme(product_churn_fig), config={"displayModeBar": False})
show_table(product_summary[[
    "Recorded product count", "Customers", "Retained", "Exited",
    "Observed churn (%)", "Active share (%)", "Card ownership (%)",
    "Average tenure (years)", "Average engagement score",
]].round(2))

st.markdown("**Product depth × engagement matrix**")
product_activity = (
    view.assign(
        Engagement=np.where(view["IsActiveMember"].eq(1), "Active", "Inactive")
    )
    .groupby(["NumOfProducts", "Engagement"], observed=True)
    .agg(Customers=("Exited", "size"), Exited=("Exited", "sum"))
    .reset_index()
)
product_activity["Observed churn (%)"] = (
    product_activity["Exited"] / product_activity["Customers"] * 100
).round(2)
product_activity = product_activity.rename(columns={
    "NumOfProducts": "Recorded product count",
    "Engagement": "Engagement status",
})
show_table(product_activity)

st.markdown("**Card ownership context**")
card_summary = (
    view.groupby("HasCrCard", dropna=False)
    .agg(Customers=("Exited", "size"), Exited=("Exited", "sum"),
         AverageProducts=("NumOfProducts", "mean"),
         ActiveCustomers=("IsActiveMember", "sum"))
    .reset_index()
)
card_summary["Retained"] = card_summary["Customers"] - card_summary["Exited"]
card_summary["Observed churn (%)"] = (
    card_summary["Exited"] / card_summary["Customers"] * 100
).round(2)
card_summary["Card ownership group"] = card_summary["HasCrCard"].map({
    0: "No recorded card", 1: "Recorded card owner"
}).fillna("Unknown")
show_table(card_summary[[
    "Card ownership group", "Customers", "Retained", "Exited",
    "Observed churn (%)", "AverageProducts", "ActiveCustomers",
]].rename(columns={
    "AverageProducts": "Average product count",
    "ActiveCustomers": "Active customers",
}).round(2))
st.caption(
    "Interpretation guardrail: product count is portfolio depth, not proof of product utilisation. "
    "Card ownership is not card activation or spending. Cohort churn is retrospective association, "
    "not evidence that holding more products or a card causes retention."
)

# Customer lifecycle intelligence: tenure cohorts and age-tenure interaction.
st.markdown(
    '<div class="eb-terminal-head"><div class="eb-terminal-title">Customer Lifecycle Intelligence</div><div class="eb-terminal-meta">TENURE · AGE COHORT · RELATIONSHIP MATURITY</div></div>',
    unsafe_allow_html=True,
)
st.markdown("### Relationship Tenure Observatory")
st.caption("Explore how observed retention differs across customer-tenure bands. This is a cross-sectional cohort comparison, not a longitudinal customer journey.")
lifecycle_view = view.copy()
lifecycle_view["TenureBand"] = pd.cut(
    pd.to_numeric(lifecycle_view["Tenure"], errors="coerce"),
    bins=[-1, 2, 5, 8, 10],
    labels=["0–2 years", "3–5 years", "6–8 years", "9–10 years"],
    include_lowest=True,
)
tenure_summary = (
    lifecycle_view.dropna(subset=["TenureBand"])
    .groupby("TenureBand", observed=True)
    .agg(
        Customers=("Exited", "size"),
        Exited=("Exited", "sum"),
        AverageAge=("Age", "mean"),
        AverageProducts=("NumOfProducts", "mean"),
        AverageBalance=("Balance", "mean"),
        AverageEngagementScore=("EngagementScore", "mean"),
    )
    .reset_index()
)
tenure_summary["Retained"] = tenure_summary["Customers"] - tenure_summary["Exited"]
tenure_summary["Observed churn (%)"] = (
    tenure_summary["Exited"] / tenure_summary["Customers"] * 100
).round(2)
tenure_summary["Observed retention (%)"] = (
    tenure_summary["Retained"] / tenure_summary["Customers"] * 100
).round(2)
tenure_summary = tenure_summary[[
    "TenureBand", "Customers", "Retained", "Exited",
    "Observed retention (%)", "Observed churn (%)",
    "AverageAge", "AverageProducts", "AverageBalance", "AverageEngagementScore",
]]
life_a, life_b = st.columns(2)
with life_a:
    st.markdown("**Observed churn by relationship tenure**")
    if not tenure_summary.empty:
        tenure_fig = px.bar(
            tenure_summary, x="TenureBand", y="Observed churn (%)",
            text="Observed churn (%)", color="Observed churn (%)",
            color_continuous_scale=["#FCE7F3", "#F472B6", "#BE185D", "#831843"],
            hover_data=["Customers", "Exited", "Retained"],
        )
        tenure_fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside", cliponaxis=False)
        tenure_fig.update_layout(
            showlegend=False, coloraxis_showscale=False,
            xaxis_title="Customer tenure band", yaxis_title="Observed churn (%)",
            margin=dict(l=8, r=18, t=16, b=8), height=300,
            yaxis_range=[0, max(10, float(tenure_summary["Observed churn (%)"].max()) * 1.2)],
        )
        show_chart(apply_plotly_theme(tenure_fig), config={"displayModeBar": False})
    else:
        st.info("Tenure cohort data is unavailable for this view.")
with life_b:
    st.markdown("**Customer volume by relationship tenure**")
    if not tenure_summary.empty:
        tenure_volume = px.bar(
            tenure_summary, x="TenureBand", y="Customers",
            text="Customers", color="TenureBand",
            color_discrete_sequence=["#F9A8D4", "#F472B6", "#BE185D", "#831843"],
        )
        tenure_volume.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
        tenure_volume.update_layout(
            showlegend=False, xaxis_title="Customer tenure band",
            yaxis_title="Customers", margin=dict(l=8, r=18, t=16, b=8), height=300,
        )
        show_chart(apply_plotly_theme(tenure_volume), config={"displayModeBar": False})
show_table(tenure_summary.round({
    "Observed retention (%)": 2, "Observed churn (%)": 2,
    "AverageAge": 2, "AverageProducts": 2,
    "AverageBalance": 2, "AverageEngagementScore": 2,
}).rename(columns={
    "TenureBand": "Relationship tenure",
    "AverageAge": "Average age",
    "AverageProducts": "Average products",
    "AverageBalance": "Average balance (dataset units)",
    "AverageEngagementScore": "Average engagement score",
}))
st.markdown("**Age × tenure interaction**")
age_tenure = (
    lifecycle_view.dropna(subset=["TenureBand", "AgeGroup"])
    .groupby(["AgeGroup", "TenureBand"], observed=True)
    .agg(Customers=("Exited", "size"), Exited=("Exited", "sum"))
    .reset_index()
)
age_tenure["Observed churn (%)"] = (
    age_tenure["Exited"] / age_tenure["Customers"] * 100
).round(2)
show_table(age_tenure.rename(columns={
    "AgeGroup": "Age cohort", "TenureBand": "Relationship tenure",
    "Observed churn (%)": "Observed churn (%)",
}))
st.caption(
    "Tenure bands are derived from the recorded 0–10 year tenure field. "
    "The age-by-tenure table is descriptive; cohort size matters when comparing rates. "
    "The dataset contains one reporting-year snapshot and does not track month-by-month customer transitions."
)

# Financial relationship intelligence: relative customer value and balance distribution.
st.markdown(
    '<div class="eb-terminal-head"><div class="eb-terminal-title">Financial Relationship Intelligence</div><div class="eb-terminal-meta">CUSTOMER VALUE · BALANCE PROFILE · FINANCIAL ATTRIBUTES</div></div>',
    unsafe_allow_html=True,
)
st.markdown("### Relative Customer Attribute Score & Financial Observatory")
st.caption(
    "A relative customer-attribute view using balance, estimated salary and credit score. "
    "It does not measure bank revenue, profitability, assets under management or customer lifetime value."
)

financial_view = view.copy()
financial_view["FinancialValueScore"] = pd.to_numeric(
    financial_view["FinancialValueScore"], errors="coerce"
)
financial_view = financial_view.dropna(subset=["CustomerValueSegment", "FinancialValueScore"])
segment_order = ["Low", "Moderate", "High", "Premium"]
financial_segment = (
    financial_view.groupby("CustomerValueSegment", observed=True)
    .agg(
        Customers=("Exited", "size"),
        Exited=("Exited", "sum"),
        AverageBalance=("Balance", "mean"),
        MedianBalance=("Balance", "median"),
        TotalCustomerBalance=("Balance", "sum"),
        AverageEstimatedSalary=("EstimatedSalary", "mean"),
        AverageCreditScore=("CreditScore", "mean"),
        AverageFinancialValueScore=("FinancialValueScore", "mean"),
    )
    .reindex(segment_order)
    .dropna(subset=["Customers"])
    .reset_index()
)
financial_segment["Retained"] = financial_segment["Customers"] - financial_segment["Exited"]
financial_segment["Observed churn (%)"] = (
    financial_segment["Exited"] / financial_segment["Customers"] * 100
).round(2)
financial_segment["Observed retention (%)"] = (
    financial_segment["Retained"] / financial_segment["Customers"] * 100
).round(2)

fv1, fv2, fv3, fv4 = st.columns(4)
fv1.metric("Customer balance total", f"{financial_view['Balance'].sum():,.0f}")
fv2.metric("Average customer balance", f"{financial_view['Balance'].mean():,.0f}")
fv3.metric("Median customer balance", f"{financial_view['Balance'].median():,.0f}")
fv4.metric("Average relative attribute score", f"{financial_view['FinancialValueScore'].mean():.3f}")

fin_left, fin_right = st.columns(2)
with fin_left:
    st.markdown("**Relative value score by customer segment**")
    if not financial_segment.empty:
        value_score_fig = px.bar(
            financial_segment, x="CustomerValueSegment", y="AverageFinancialValueScore",
            text="AverageFinancialValueScore",
            color="CustomerValueSegment",
            category_orders={"CustomerValueSegment": segment_order},
            color_discrete_sequence=["#F9A8D4", "#F472B6", "#BE185D", "#831843"],
        )
        value_score_fig.update_traces(texttemplate="%{text:.3f}", textposition="outside", cliponaxis=False)
        value_score_fig.update_layout(
            showlegend=False, xaxis_title="Relative value segment",
            yaxis_title="Average financial value score",
            margin=dict(l=8, r=18, t=16, b=8), height=310,
        )
        show_chart(apply_plotly_theme(value_score_fig), config={"displayModeBar": False})
with fin_right:
    st.markdown("**Observed churn by relative value segment**")
    if not financial_segment.empty:
        value_churn_fig = px.bar(
            financial_segment, x="CustomerValueSegment", y="Observed churn (%)",
            text="Observed churn (%)", color="Observed churn (%)",
            category_orders={"CustomerValueSegment": segment_order},
            color_continuous_scale=["#FCE7F3", "#F472B6", "#BE185D", "#831843"],
            hover_data=["Customers", "Exited", "Retained"],
        )
        value_churn_fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside", cliponaxis=False)
        value_churn_fig.update_layout(
            showlegend=False, coloraxis_showscale=False,
            xaxis_title="Relative value segment", yaxis_title="Observed churn (%)",
            margin=dict(l=8, r=18, t=16, b=8), height=310,
        )
        show_chart(apply_plotly_theme(value_churn_fig), config={"displayModeBar": False})

st.markdown("**Financial profile by customer-value segment**")
show_table(financial_segment.rename(columns={
    "CustomerValueSegment": "Relative value segment",
    "AverageBalance": "Average balance (dataset units)",
    "MedianBalance": "Median balance (dataset units)",
    "TotalCustomerBalance": "Total customer balance (dataset units)",
    "AverageEstimatedSalary": "Average estimated salary (source units)",
    "AverageCreditScore": "Average credit score",
    "AverageFinancialValueScore": "Average relative value score",
}).round(3))

balance_distribution = financial_view.copy()
balance_distribution["BalanceBand"] = pd.qcut(
    balance_distribution["Balance"].rank(method="first"),
    q=4, labels=["Lower balance quartile", "Mid-lower quartile",
                 "Mid-upper quartile", "Upper balance quartile"],
)
balance_bands = (
    balance_distribution.groupby("BalanceBand", observed=True)
    .agg(Customers=("Exited", "size"), Exited=("Exited", "sum"),
         AverageBalance=("Balance", "mean"),
         AverageValueScore=("FinancialValueScore", "mean"))
    .reset_index()
)
balance_bands["Observed churn (%)"] = (
    balance_bands["Exited"] / balance_bands["Customers"] * 100
).round(2)
st.markdown("**Balance distribution bands**")
show_table(balance_bands.rename(columns={
    "BalanceBand": "Balance cohort",
    "AverageBalance": "Average balance (dataset units)",
    "AverageValueScore": "Average relative value score",
}).round(3))
st.caption(
    "FinancialValueScore = 0.50 × balance percentile rank + 0.30 × estimated-salary percentile rank "
    "+ 0.20 × credit-score percentile rank, calculated on the full loaded population. "
    "The four segments are relative sample quartiles; tied scores can yield fewer than four distinct bands. "
    "The score is sample-dependent and can change when the reference population changes. Balance quartiles "
    "above are calculated within the current filtered view. Source currency is unspecified. "
    "This proxy is not profitability, revenue, deposits, assets under management or verified CLV."
)

# Relationship Portfolio Pulse: four mutually exclusive service cohorts.
st.markdown(
    '<div class="eb-terminal-head"><div class="eb-terminal-title">Relationship Portfolio Pulse</div><div class="eb-terminal-meta">4 MUTUALLY EXCLUSIVE COHORTS · CURRENT FILTER VIEW</div></div>',
    unsafe_allow_html=True,
)
st.markdown("### Relationship Portfolio Matrix")
st.caption("A service-oriented segmentation view combining engagement status and product depth. Cohorts are mutually exclusive and recalculated from the current filters.")
pulse_rules = [
    ("Active · Multi-product", view["IsActiveMember"].eq(1) & view["NumOfProducts"].ge(2),
     "Recognise engagement; review service quality and product suitability."),
    ("Active · Single-product", view["IsActiveMember"].eq(1) & view["NumOfProducts"].eq(1),
     "Explore needs-based product fit; avoid automatic cross-selling."),
    ("Inactive · Multi-product", view["IsActiveMember"].eq(0) & view["NumOfProducts"].ge(2),
     "Consider a permission-checked service check-in and understand disengagement."),
    ("Inactive · Single-product", view["IsActiveMember"].eq(0) & view["NumOfProducts"].eq(1),
     "Candidate for a small, controlled re-engagement pilot."),
]
pulse_rows = []
for cohort_label, cohort_mask, suggested_review in pulse_rules:
    cohort = view.loc[cohort_mask]
    cohort_n = len(cohort)
    cohort_exited = int(cohort["Exited"].sum()) if cohort_n else 0
    pulse_rows.append({
        "Relationship cohort": cohort_label,
        "Customers": cohort_n,
        "Retained": cohort_n - cohort_exited,
        "Exited": cohort_exited,
        "Observed churn (%)": round(cohort_exited / cohort_n * 100, 2) if cohort_n else np.nan,
        "Average tenure (years)": round(float(cohort["Tenure"].mean()), 2) if cohort_n else np.nan,
        "Average balance (dataset units)": round(float(cohort["Balance"].mean()), 2) if cohort_n else np.nan,
        "Suggested service review": suggested_review,
    })
pulse_summary = pd.DataFrame(pulse_rows)
pulse_total = int(pulse_summary["Customers"].sum())
pulse_left, pulse_right = st.columns([1.1, 1.35])
with pulse_left:
    st.markdown("**Cohort distribution**")
    pulse_mix = pulse_summary[["Relationship cohort", "Customers"]].copy()
    pulse_fig = px.bar(
        pulse_mix, x="Customers", y="Relationship cohort", orientation="h",
        text="Customers", color="Relationship cohort",
        color_discrete_sequence=["#F9A8D4", "#F472B6", "#BE185D", "#831843"],
    )
    pulse_fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
    pulse_fig.update_layout(
        showlegend=False, xaxis_title="Customers", yaxis_title="",
        margin=dict(l=8, r=28, t=12, b=8), height=300,
    )
    show_chart(apply_plotly_theme(pulse_fig), config={"displayModeBar": False})
with pulse_right:
    st.markdown("**Observed retention outcomes by cohort**")
    pulse_churn = pulse_summary.dropna(subset=["Observed churn (%)"]).sort_values("Observed churn (%)", ascending=True)
    if not pulse_churn.empty:
        pulse_rate_fig = px.bar(
            pulse_churn, x="Observed churn (%)", y="Relationship cohort",
            orientation="h", text="Observed churn (%)",
            color="Observed churn (%)",
            color_continuous_scale=["#FCE7F3", "#F472B6", "#BE185D", "#831843"],
            hover_data=["Customers", "Exited", "Retained"],
        )
        pulse_rate_fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside", cliponaxis=False)
        pulse_rate_fig.update_layout(
            showlegend=False, coloraxis_showscale=False,
            xaxis_title="Observed churn (%)", yaxis_title="",
            margin=dict(l=8, r=28, t=12, b=8), height=300,
            xaxis_range=[0, max(10, float(pulse_churn["Observed churn (%)"].max()) * 1.2)],
        )
        show_chart(apply_plotly_theme(pulse_rate_fig), config={"displayModeBar": False})
    else:
        st.info("No cohort outcomes are available for the current view.")
show_table(pulse_summary)
st.caption(
    f"Coverage check: {pulse_total:,} of {len(view):,} customers assigned to exactly one displayed cohort. "
    "Customers with three or more products are included in the multi-product cohorts. "
    "Suggested reviews are hypotheses, not proven interventions; observed churn is retrospective and not a forecast."
)

st.divider()

with st.expander("KPI methodology and interpretation", expanded=False):
    st.markdown(
        """
        - **Engagement Retention Ratio above 1.0:** active customers have a higher observed retention rate than inactive customers. This is an association, not proof that activity caused retention.
        - **Product Depth Index above 1.0:** retained customers have a higher average product count than exited customers in the current view.
        - **High-Balance Disengagement:** the balance cut-off is the 75th percentile of the full loaded dataset; the numerator and denominator are calculated within the current filtered view.
        - **Credit Card Stickiness:** a positive value means card owners have a higher observed retention rate; it does not establish that card ownership improves retention.
        - **Relationship Strength Index:** a transparent, exploratory score based on recorded activity and product count; it is not a validated bank metric or an individual customer risk score.
        """
    )
    st.caption(
        f"High-balance threshold (full dataset): {project_kpis['high_balance_threshold']:,.2f} | "
        f"High-balance customers in current view: {project_kpis['high_balance_customers']:,} | "
        f"Inactive high-balance customers in current view: {project_kpis['high_balance_inactive_customers']:,}."
    )

st.markdown("### Executive Decision Brief")
st.caption("Three descriptive cohort lenses to help prioritize further investigation. These are associations, not causal explanations or automated customer decisions.")

country_brief = group_table(view, "Geography").sort_values(["ChurnRate", "Customers"], ascending=[False, False])
product_brief = group_table(view, "NumOfProducts").sort_values(["ChurnRate", "Customers"], ascending=[False, False])
inactive_high_balance = view[view["IsActiveMember"].eq(0) & view["HighBalance"]]
brief_cols = st.columns(3)

with brief_cols[0]:
    if not country_brief.empty:
        row = country_brief.iloc[0]
        st.metric("Highest-churn country in view", str(row["Geography"]), f"{row['ChurnRate']:.2f}% churn")
        st.caption(f"{int(row['Customers']):,} customers · {int(row['ExitedCustomers']):,} exited")
    else:
        st.metric("Highest-churn country in view", "N/A")

with brief_cols[1]:
    if not product_brief.empty:
        row = product_brief.iloc[0]
        st.metric("Highest-churn product-count cohort", f"{row['NumOfProducts']} products", f"{row['ChurnRate']:.2f}% churn")
        st.caption(f"{int(row['Customers']):,} customers · {int(row['ExitedCustomers']):,} exited")
    else:
        st.metric("Highest-churn product-count cohort", "N/A")

with brief_cols[2]:
    high_inactive_churn = float(inactive_high_balance["Exited"].mean() * 100) if len(inactive_high_balance) else np.nan
    st.metric("High-balance inactive cohort", f"{len(inactive_high_balance):,} customers",
              f"{high_inactive_churn:.2f}% churn" if pd.notna(high_inactive_churn) else "No cohort")
    st.caption(f"Exited: {int(inactive_high_balance['Exited'].sum()):,}" if len(inactive_high_balance) else "No customers in this cohort under current filters.")

brief_left, brief_right = st.columns([1.15, 1])
with brief_left:
    st.markdown("**Country performance**")
    chart_group(country_brief.sort_values("Customers", ascending=False), "Geography",
                "Customer distribution and churn by country")
with brief_right:
    st.markdown("**Product-count performance**")
    chart_group(product_brief.sort_values("Customers", ascending=False), "NumOfProducts",
                "Customer distribution and churn by product count")

# Europe Banking Map: filtered country-level portfolio intelligence.
st.markdown("### Europe Banking Map")
st.caption("A geographic overview of the three markets in this dataset. Hover over a country for customer, retention and churn details.")
country_map = country_brief.copy()
iso_lookup = {"France": "FRA", "Germany": "DEU", "Spain": "ESP"}
country_map["ISO3"] = country_map["Geography"].map(iso_lookup)
country_map = country_map.dropna(subset=["ISO3"])
if country_map.empty:
    st.info("No France, Germany or Spain records match the current portfolio filters.")
else:
    map_col, focus_col = st.columns([1.65, 1])
    with map_col:
        europe_fig = px.choropleth(
            country_map, locations="ISO3", locationmode="ISO-3",
            color="ChurnRate", hover_name="Geography",
            hover_data={"Customers": True, "ExitedCustomers": True, "Retained": True,
                        "ChurnRate": ":.2f", "ISO3": False},
            color_continuous_scale=["#FCE7F3", "#F472B6", "#BE185D", "#831843"],
            range_color=(0, max(35, float(country_map["ChurnRate"].max()))),
            scope="europe", projection="mercator",
        )
        europe_fig.update_geos(
            showframe=False, showcoastlines=True, coastlinecolor="rgba(244,114,182,.35)",
            showland=True, landcolor="#211827", showcountries=True,
            countrycolor="rgba(244,114,182,.28)", bgcolor="rgba(0,0,0,0)",
            lataxis_range=[34, 57], lonaxis_range=[-12, 32],
        )
        europe_fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=10, b=0), height=410,
            coloraxis_colorbar=dict(title="Churn %", tickfont=dict(color="#FCE7F3")),
        )
        show_chart(apply_plotly_theme(europe_fig), config={"displayModeBar": False})
    with focus_col:
        st.markdown("**Open a Country Intelligence Room**")
        available_countries = country_map["Geography"].tolist()
        selected_country = st.selectbox(
            "Select country", available_countries, key="europe_map_country_focus",
            label_visibility="collapsed",
        )
        selected_row = country_map.loc[country_map["Geography"].eq(selected_country)].iloc[0]
        st.metric("Customers", f"{int(selected_row['Customers']):,}")
        st.metric("Retained customers", f"{int(selected_row['Retained']):,}")
        st.metric("Observed churn", f"{selected_row['ChurnRate']:.2f}%")
        st.caption("Use the matching country tab below to explore engagement and product details.")
st.markdown("---")

# Executive comparison desk for the selected European country portfolios.
st.markdown("### Country Performance Comparison")
st.caption("Compare customer scale, retention and observed churn across the countries currently represented by the active filters.")
comparison_data = country_brief.copy()
if comparison_data.empty:
    st.info("No country data is available for the current portfolio filters.")
else:
    comparison_data["RetentionRate"] = (
        comparison_data["Retained"] / comparison_data["Customers"] * 100
    )
    comparison_left, comparison_right = st.columns(2)
    with comparison_left:
        churn_fig = px.bar(
            comparison_data.sort_values("ChurnRate", ascending=True),
            x="ChurnRate", y="Geography", orientation="h",
            text="ChurnRate", color="ChurnRate",
            color_continuous_scale=["#FCE7F3", "#F472B6", "#BE185D", "#831843"],
            title="Observed churn rate by country",
            hover_data={"Customers": True, "ExitedCustomers": True, "ChurnRate": ":.2f"},
        )
        churn_fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside", cliponaxis=False)
        churn_fig.update_layout(
            xaxis_title="Churn rate (%)", yaxis_title="",
            margin=dict(l=10, r=25, t=55, b=10), coloraxis_showscale=False,
            xaxis_range=[0, max(10, float(comparison_data["ChurnRate"].max()) * 1.2)],
        )
        show_chart(apply_plotly_theme(churn_fig), config={"displayModeBar": False})
    with comparison_right:
        volume_fig = px.bar(
            comparison_data.sort_values("Customers", ascending=True),
            x="Customers", y="Geography", orientation="h",
            text="Customers", color="Geography",
            color_discrete_sequence=["#F9A8D4", "#F472B6", "#BE185D"],
            title="Customer portfolio size by country",
            hover_data={"Retained": True, "ExitedCustomers": True},
        )
        volume_fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
        volume_fig.update_layout(
            xaxis_title="Customers", yaxis_title="",
            margin=dict(l=10, r=25, t=55, b=10),
        )
        show_chart(apply_plotly_theme(volume_fig), config={"displayModeBar": False})
    comparison_table = comparison_data[[
        "Geography", "Customers", "Retained", "ExitedCustomers", "RetentionRate", "ChurnRate"
    ]].rename(columns={"RetentionRate": "RetentionRatePct", "ChurnRate": "ChurnRatePct"})
    show_table(comparison_table.round({"RetentionRatePct": 2, "ChurnRatePct": 2}))

# Country Banking Rooms: focused views for the three markets in this portfolio.
st.markdown("### Country Banking Rooms")
st.caption("Country-level relationship intelligence for France, Germany and Spain. Results follow the active portfolio filters.")
country_tabs = st.tabs(["🇫🇷 France", "🇩🇪 Germany", "🇪🇸 Spain"])
for country_tab, country_name in zip(country_tabs, ["France", "Germany", "Spain"]):
    with country_tab:
        country_view = view.loc[view["Geography"].astype(str).eq(country_name)].copy()
        if country_view.empty:
            st.info(f"No {country_name} customers match the current portfolio filters. Adjust the Geography or other filters to view this country.")
            continue
        country_insignia = {"France": "FR", "Germany": "DE", "Spain": "ES"}.get(country_name, "EU")
        st.markdown(
            f"""
            <section class="eb-country-plaque">
                <div class="eb-country-seal">{country_insignia}</div>
                <div class="eb-country-copy">
                    <div class="eb-country-kicker">EUROPEAN BANK · PRIVATE MARKETS DIVISION</div>
                    <div class="eb-country-name">{country_name} <span>Relationship Intelligence</span></div>
                    <div class="eb-country-desc">COUNTRY PORTFOLIO FLOOR&nbsp;&nbsp; / &nbsp;&nbsp;LIVE FILTERED VIEW</div>
                </div>
                <div class="eb-country-live"><i></i> ANALYTICS ACTIVE</div>
            </section>
            """,
            unsafe_allow_html=True,
        )
        country_customers = len(country_view)
        country_exited = int(country_view["Exited"].sum())
        country_retained = country_customers - country_exited
        country_churn = country_exited / country_customers * 100
        country_active = country_view.loc[country_view["IsActiveMember"].eq(1)]
        country_inactive = country_view.loc[country_view["IsActiveMember"].eq(0)]
        active_churn = float(country_active["Exited"].mean() * 100) if len(country_active) else np.nan
        inactive_churn = float(country_inactive["Exited"].mean() * 100) if len(country_inactive) else np.nan
        st.markdown(f"**{country_name} · Customer Relationship Overview**")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Customers", f"{country_customers:,}")
        k2.metric("Retained", f"{country_retained:,}", f"{country_retained/country_customers*100:.2f}%")
        k3.metric("Exited", f"{country_exited:,}", f"{country_churn:.2f}% churn")
        k4.metric("Average balance (dataset units)", f"{country_view['Balance'].mean():,.0f}")
        left, right = st.columns(2)
        with left:
            st.markdown("**Engagement profile**")
            engagement_country = group_table(country_view.assign(ActivityStatus=np.where(country_view["IsActiveMember"].eq(1), "Active", "Inactive")), "ActivityStatus")
            show_table(engagement_country)
            st.caption(f"Active cohort churn: {active_churn:.2f}%" if pd.notna(active_churn) else "Active cohort: no records")
            st.caption(f"Inactive cohort churn: {inactive_churn:.2f}%" if pd.notna(inactive_churn) else "Inactive cohort: no records")
        with right:
            st.markdown("**Product relationship profile**")
            product_country = group_table(country_view, "NumOfProducts")
            show_table(product_country)
            st.metric("Average products per customer", f"{country_view['NumOfProducts'].mean():.2f}")

        # Executive signals are descriptive cohort comparisons, not causal explanations.
        st.markdown("**Executive Country Signals**")
        signal_a, signal_b, signal_c = st.columns(3)
        engagement_gap = inactive_churn - active_churn if pd.notna(inactive_churn) and pd.notna(active_churn) else np.nan
        signal_a.metric(
            "Inactive vs active churn gap",
            f"{engagement_gap:+.2f} pp" if pd.notna(engagement_gap) else "N/A",
            help="Difference between observed inactive-cohort and active-cohort churn rates.",
        )
        product_signal = (
            country_view.groupby("NumOfProducts", dropna=False)["Exited"]
            .agg(Customers="size", Exited="sum", ChurnRate="mean")
            .reset_index()
        )
        product_signal["ChurnRate"] = product_signal["ChurnRate"] * 100
        if not product_signal.empty:
            highest_product = product_signal.sort_values(
                ["ChurnRate", "Customers"], ascending=[False, False]
            ).iloc[0]
            signal_b.metric(
                "Highest-churn product cohort",
                f"{highest_product['NumOfProducts']:g} product(s)",
                f"{highest_product['ChurnRate']:.2f}% · n={int(highest_product['Customers']):,}",
                help="Highest observed churn rate among product-count cohorts in this country.",
            )
            signal_c.metric(
                "Customers in that cohort",
                f"{int(highest_product['Customers']):,}",
                f"{int(highest_product['Exited']):,} exited",
            )
        else:
            signal_b.metric("Highest-churn product cohort", "N/A")
            signal_c.metric("Customers in that cohort", "N/A")
        st.caption(
            "Signals are descriptive and based on the current filtered country cohort. "
            "Small cohort sizes should be interpreted cautiously; these patterns do not establish causation."
        )
        st.caption("The source dataset does not specify a currency, so balances are shown in original dataset units. These are cohort-level descriptive results, not individual customer risk assessments.")

st.info(
    "Executive interpretation: investigate the highest-churn cohorts with their customer counts and "
    "business context. Validate causes through customer research and controlled retention tests before "
    "changing service, pricing or eligibility decisions."
)

st.markdown("### Executive Recommendations & Action Priorities")
st.caption("Evidence-led hypotheses generated from the current filtered portfolio. These are proposed investigations and controlled tests—not automated decisions or causal conclusions.")

def _action_cohort(label, cohort, proposed_action, success_measure):
    count = len(cohort)
    exits = int(cohort["Exited"].sum()) if count else 0
    rate = float(cohort["Exited"].mean() * 100) if count else np.nan
    return {
        "Priority cohort": label,
        "Customers": count,
        "Exited": exits,
        "Observed churn": f"{rate:.2f}%" if pd.notna(rate) else "N/A",
        "Suggested investigation / test": proposed_action,
        "Measure of success": success_measure,
    }

action_rows = [
    _action_cohort(
        "Inactive, high-balance customers",
        view[view["IsActiveMember"].eq(0) & view["HighBalance"]],
        "Conduct service-needs interviews; pilot a consent-based relationship-manager check-in against a holdout group.",
        "Incremental reactivation and retention versus holdout; complaint and opt-out rates.",
    ),
    _action_cohort(
        "Single-product customers",
        view[view["NumOfProducts"].eq(1)],
        "Explore unmet needs and product-fit barriers; test relevant, suitability-led product education—never pressure-based cross-selling.",
        "Product engagement and retention versus holdout; suitability and complaint outcomes.",
    ),
    _action_cohort(
        "Customers aged 46–55",
        view[view["Age"].between(46, 55)],
        "Use customer research to understand service friction and life-stage needs before designing any segment-specific support.",
        "Research response themes, service resolution and subsequent retention trend.",
    ),
    _action_cohort(
        "Inactive customers overall",
        view[view["IsActiveMember"].eq(0)],
        "Test low-friction digital or human outreach to understand inactivity and identify service issues.",
        "Reactivation rate and churn difference versus a randomized holdout.",
    ),
]
show_table(pd.DataFrame(action_rows))

st.markdown("#### Recommended execution sequence")
priority_steps = [
    ("01 · Diagnose", "Start with inactive, high-balance customers. Validate the cohort size and understand reasons for disengagement before designing an intervention."),
    ("02 · Pilot", "Run a small, consent-aware outreach experiment with a randomized holdout. Predefine the primary outcome and observation window."),
    ("03 · Evaluate", "Compare incremental retention/reactivation against the holdout; monitor complaints, opt-outs, suitability and service quality."),
    ("04 · Scale carefully", "Expand only when results are credible, operationally feasible and fair across customer groups; otherwise revise or stop the intervention."),
]
for heading, detail in priority_steps:
    st.markdown(f"**{heading}**")
    st.write(detail)

st.warning(
    f"Decision guardrail: cohort churn rates describe this {reporting_period_label} dataset; they do not explain individual behaviour "
    "or establish causation. Do not use these exploratory segments alone for pricing, credit eligibility, "
    "service restriction or other adverse customer decisions."
)

# Four core modules required by the project documentation.
module_tabs = st.tabs([
    "Engagement vs Churn",
    "Product Utilization Impact",
    "High-Value Disengaged Detector",
    "Retention Strength Scoring",
])
with module_tabs[0]:
    st.markdown("**Engagement vs churn overview**")
    engagement_table = group_table(view, "ActivityStatus")
    show_table(engagement_table)
    chart_group(engagement_table, "ActivityStatus", "Retention and churn by engagement status")
    st.metric("Engagement Retention Ratio (active retention ÷ inactive retention)",
              f"{project_kpis['engagement_retention_ratio']:.3f}" if np.isfinite(project_kpis["engagement_retention_ratio"]) else "N/A")
    st.caption("Operational definition: active-customer retention rate divided by inactive-customer retention rate. Above 1 means the active cohort has higher observed retention.")
with module_tabs[1]:
    st.markdown("**Product ownership & recorded product depth — not transaction utilization**")
    product_table = group_table(view, "NumOfProducts")
    show_table(product_table)
    chart_group(product_table, "NumOfProducts", "Customer count and churn by product count")
    st.metric("Product Depth Index (retained avg. products ÷ exited avg. products)",
              f"{project_kpis['product_depth_index']:.3f}" if np.isfinite(project_kpis["product_depth_index"]) else "N/A")
    st.caption("This is a recorded product-count / ownership-depth comparison, not actual product utilization. The source has no product identities, transactions, spend, usage frequency or last-used dates; HasCrCard is ownership only. Product Depth Index compares mean recorded product counts for retained versus exited customers.")
with module_tabs[2]:
    st.markdown("**Upper-quartile relative proxy-score disengagement**")
    # Keep the upper-quartile score threshold stable across dashboard filters.
    high_value = view["FinancialValueScore"].ge(df["FinancialValueScore"].quantile(.75))
    at_risk = view[high_value & view["IsActiveMember"].eq(0)]
    high_value_count = int(high_value.sum())
    disengagement = len(at_risk) / high_value_count * 100 if high_value_count else 0
    a,b,c = st.columns(3)
    a.metric("Upper-quartile proxy-score customers", f"{high_value_count:,}")
    b.metric("Inactive upper-quartile customers", f"{len(at_risk):,}")
    c.metric("Proxy-score disengagement rate", pct(disengagement))
    st.metric("High-Balance Disengagement Rate", pct(project_kpis["high_balance_disengagement_rate_pct"]))
    st.caption(f"High-balance cut-off fixed at full-dataset Q75: {project_kpis['high_balance_threshold']:,.2f}; filtered high-balance customers: {project_kpis['high_balance_customers']:,}.")
    st.caption("This detector selects the upper quartile of the exploratory relative attribute score—not verified profitable or high-lifetime-value customers. The score uses balance (50%), estimated salary (30%) and credit score (20%) percentile ranks. Aggregate counts only; no customer identifiers are displayed.")
with module_tabs[3]:
    st.markdown("**Retention strength scoring panels**")
    card_impact = project_kpis["credit_card_stickiness_score_pp"]
    a,b,c = st.columns(3)
    a.metric("Average Relationship Strength Index", f"{project_kpis['relationship_strength_index_mean']:.2f}")
    b.metric("Card-owner vs non-owner retention gap", f"{card_impact:+.2f} pp" if pd.notna(card_impact) else "N/A")
    c.metric("Average Engagement Score", f"{view['EngagementScore'].mean():.2f}")
    st.caption("Descriptive difference: card-owner retention rate minus non-owner retention rate, in percentage points. This is an ownership-group association, not a causal impact or a measure of card usage. RSI uses the documented formula in this dashboard.")

st.markdown(
    '<div class="eb-terminal-head"><div class="eb-terminal-title">Banking Intelligence Departments</div><div class="eb-terminal-meta">16 ANALYTICAL LENSES · 5 DEPARTMENTS</div></div>',
    unsafe_allow_html=True,
)
st.markdown("### 16-Point Analytical Detail")
st.caption("Browse the full analysis through five focused areas. All 16 points remain available and respond to the shared filters above.")
analysis_tabs = st.tabs(["01 - Customer & Retention", "02 - Customer Segments", "03 - Engagement & Products", "04 - Financial & Value", "05 - Risk & Strategy"])
with analysis_tabs[0]:
    st.markdown("### Customer & Retention Intelligence")
    st.caption("Portfolio-level retention signals and cohort comparisons for the selected geography and shared filters.")

    retained_view = int((view["Exited"] == 0).sum())
    exited_view = int(view["Exited"].sum())
    retention_view = float((view["Exited"] == 0).mean() * 100) if len(view) else np.nan
    churn_view = float(view["Exited"].mean() * 100) if len(view) else np.nan
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Customers analysed", f"{len(view):,}")
    r2.metric("Retained customers", f"{retained_view:,}")
    r3.metric("Retention rate", f"{retention_view:.2f}%" if pd.notna(retention_view) else "N/A")
    r4.metric("Churn rate", f"{churn_view:.2f}%" if pd.notna(churn_view) else "N/A")

    activity_retention = group_table(view, "ActivityStatus")
    geography_retention = group_table(view, "Geography")
    age_retention = group_table(view, "AgeGroup")
    cohort_left, cohort_right = st.columns(2)
    with cohort_left:
        st.markdown("**Retention by engagement status**")
        show_table(activity_retention[["ActivityStatus", "Customers", "Retained", "ExitedCustomers", "ChurnRate"]]
                   .rename(columns={"ActivityStatus": "Engagement", "ExitedCustomers": "Exited", "ChurnRate": "Churn (%)"}))
        chart_group(activity_retention, "ActivityStatus", "Customer count and churn by activity")
    with cohort_right:
        st.markdown("**Retention by age cohort**")
        show_table(age_retention[["AgeGroup", "Customers", "Retained", "ExitedCustomers", "ChurnRate"]]
                   .rename(columns={"AgeGroup": "Age cohort", "ExitedCustomers": "Exited", "ChurnRate": "Churn (%)"}))
        chart_group(age_retention, "AgeGroup", "Customer count and churn by age cohort")

    if not geography_retention.empty:
        highest_churn_country = geography_retention.sort_values(["ChurnRate", "Customers"], ascending=[False, False]).iloc[0]
        st.info(
            f"Highest observed country churn in this view: {highest_churn_country['Geography']} "
            f"({highest_churn_country['ChurnRate']:.2f}% across {int(highest_churn_country['Customers']):,} customers). "
            "This is a descriptive cohort signal, not an explanation of customer behaviour."
        )
    st.caption("Retention = customers with Exited=0 ÷ customers analysed. Churn = customers with Exited=1 ÷ customers analysed. Cohort rates should be read with their customer counts.")

    # 01 Customer Overview
    def overview_extra():
        a,b,c = st.columns(3)
        a.metric("Exited", f"{int(view['Exited'].sum()):,}")
        b.metric("Retained", f"{int((view['Exited']==0).sum()):,}")
        c.metric("Countries", f"{view['Geography'].nunique()}")
        st.write("Age, tenure, balance, estimated salary and credit-score summaries")
        show_table(view[["Age","Tenure","Balance","EstimatedSalary","CreditScore"]].describe().T.reset_index().rename(columns={"index":"Measure"}))
    section(1,"Customer Overview","Establish the size and profile of the selected customer population.","Year, Geography, Age, Gender, Tenure, Balance, EstimatedSalary, CreditScore, NumOfProducts.","Validate required fields; apply the global country filter; aggregate records without exposing customer identifiers.","Customer count = number of records; average metric = sum(metric) / customer count.",view,interpretation="Use this as the baseline population profile. Customer balances and salaries are customer-level attributes, not bank assets or revenue.",extra=overview_extra)

    section(2,"Retention Intelligence","Quantify retained and exited customers and compare retention across customer cohorts.","Exited, Geography, Gender, Age, IsActiveMember, NumOfProducts.","Define Exited=0 as retained and Exited=1 as exited; calculate cohort rates on filtered records.","Retention rate = (1 − mean(Exited)) × 100; churn rate = mean(Exited) × 100.",view,"ActivityStatus", "Retention is the observed non-exit share in this dataset. It is not evidence that a particular product or campaign caused retention.")

    section(3,"Churn Intelligence","Identify how churn differs across customer groups and quantify churn burden.","Exited, IsActiveMember, Geography, Age, NumOfProducts, Tenure.","Use consistent cohort definitions and calculate exits and customer denominators for each group.","Cohort churn = exited customers in cohort / all customers in cohort × 100.",view,"ProductDepth","Prioritize investigation of cohorts with high observed churn, but validate sample size and business context before allocating interventions.")


with analysis_tabs[1]:
    st.markdown("### Geography Intelligence")
    st.caption("Country-level portfolio performance. The global Geography filter controls which countries are available in this section; other shared filters remain applied.")

    country_summary = (view.groupby("Geography", observed=True)
                       .agg(Customers=("Exited", "size"),
                            Exited=("Exited", "sum"),
                            RetentionRate=("Exited", lambda s: (1 - s.mean()) * 100),
                            ChurnRate=("Exited", lambda s: s.mean() * 100),
                            ActiveRate=("IsActiveMember", "mean"),
                            AvgBalance=("Balance", "mean"),
                            AvgProducts=("NumOfProducts", "mean"))
                       .reset_index())
    country_summary["Retained"] = country_summary["Customers"] - country_summary["Exited"]
    country_summary["ActiveRate"] = country_summary["ActiveRate"] * 100
    country_summary["RetentionRate"] = country_summary["RetentionRate"].round(2)
    country_summary["ChurnRate"] = country_summary["ChurnRate"].round(2)
    country_summary["ActiveRate"] = country_summary["ActiveRate"].round(2)
    country_summary["AvgBalance"] = country_summary["AvgBalance"].round(2)
    country_summary["AvgProducts"] = country_summary["AvgProducts"].round(2)

    st.markdown("#### Country comparison")
    show_table(country_summary.rename(columns={
        "Geography": "Country", "Exited": "Exited customers",
        "RetentionRate": "Retention (%)", "ChurnRate": "Churn (%)",
        "ActiveRate": "Active customers (%)", "AvgBalance": "Average balance",
        "AvgProducts": "Average products",
    }))
    country_chart_left, country_chart_right = st.columns(2)
    with country_chart_left:
        chart_group(country_summary.rename(columns={"Geography": "Country", "Exited": "ExitedCustomers"}), "Country",
                    "Customer distribution and churn by country")
    with country_chart_right:
        if not country_summary.empty:
            country_churn_fig = px.bar(
                country_summary, x="Geography", y="RetentionRate",
                title="Observed retention rate by country",
                text="RetentionRate", template="plotly_dark",
                labels={"Geography": "Country", "RetentionRate": "Retention (%)"},
            )
            country_churn_fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            country_churn_fig.update_layout(
                yaxis_title="Retention (%)", yaxis_range=[0, 105],
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=10, r=10, t=55, b=10),
            )
            show_chart(apply_plotly_theme(country_churn_fig))

    available_countries = sorted(view["Geography"].dropna().astype(str).unique().tolist())
    if available_countries:
        st.markdown("#### Country deep dive")
        detail_country = st.radio(
            "Select a country to load its portfolio profile",
            available_countries,
            horizontal=True,
            key="geography_country_deep_dive",
        )
        country_view = view[view["Geography"].astype(str).eq(detail_country)]
        country_customers = len(country_view)
        country_exits = int(country_view["Exited"].sum())
        country_retention = (1 - country_view["Exited"].mean()) * 100
        country_active = int(country_view["IsActiveMember"].sum())
        country_metrics = st.columns(4)
        country_metrics[0].metric("Customers", f"{country_customers:,}")
        country_metrics[1].metric("Retention", f"{country_retention:.2f}%")
        country_metrics[2].metric("Exited", f"{country_exits:,}")
        country_metrics[3].metric("Active customers", f"{country_active:,}")

        profile_left, profile_right = st.columns(2)
        with profile_left:
            st.markdown("**Age profile**")
            age_country = group_table(country_view, "AgeGroup")
            show_table(age_country.rename(columns={
                "AgeGroup": "Age cohort", "ExitedCustomers": "Exited",
                "ChurnRate": "Churn (%)",
            }))
        with profile_right:
            st.markdown("**Engagement profile**")
            activity_country = group_table(country_view, "ActivityStatus")
            show_table(activity_country.rename(columns={
                "ActivityStatus": "Engagement", "ExitedCustomers": "Exited",
                "ChurnRate": "Churn (%)",
            }))
        st.caption(
            f"{detail_country} deep dive uses {country_customers:,} customers after the current shared filters. "
            "Country differences are descriptive and may reflect customer mix or unobserved factors."
        )

    st.divider()
    st.markdown("### Customer Segmentation Intelligence")
    st.caption("Customer-value, age and gender cohorts are descriptive portfolio views. Segment scores are relative proxies, not verified profitability or official bank tiers.")

    segment_order = ["Low", "Moderate", "High", "Premium"]
    segment_view = view[view["CustomerValueSegment"].notna()].copy()
    if not segment_view.empty:
        segment_summary = (segment_view.groupby("CustomerValueSegment", observed=True)
            .agg(Customers=("Exited", "size"),
                 Exited=("Exited", "sum"),
                 RetentionRate=("Exited", lambda s: (1 - s.mean()) * 100),
                 ChurnRate=("Exited", lambda s: s.mean() * 100),
                 AvgBalance=("Balance", "mean"),
                 AvgSalary=("EstimatedSalary", "mean"),
                 AvgCreditScore=("CreditScore", "mean"))
            .reindex(segment_order).dropna(subset=["Customers"]).reset_index())
        st.markdown("**Customer-value segment overview**")
        show_table(segment_summary)
        segment_chart = px.bar(
            segment_summary, x="CustomerValueSegment", y="Customers",
            color="ChurnRate", text="Customers",
            title="Customer distribution by value segment",
            labels={"CustomerValueSegment":"Value segment","Customers":"Customers","ChurnRate":"Churn (%)"},
        )
        show_chart(apply_plotly_theme(segment_chart))

        available_segments = [name for name in segment_order
                              if segment_view["CustomerValueSegment"].eq(name).any()]
        selected_segment = st.radio(
            "Explore a customer-value segment",
            available_segments,
            horizontal=True,
            key="customer_value_segment_deep_dive",
        )
        selected_view = segment_view[segment_view["CustomerValueSegment"].eq(selected_segment)]
        seg_customers = len(selected_view)
        seg_churn = float(selected_view["Exited"].mean() * 100) if seg_customers else 0.0
        seg_retention = 100 - seg_churn
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Customers", f"{seg_customers:,}")
        m2.metric("Exited", f"{int(selected_view['Exited'].sum()):,}")
        m3.metric("Retention", pct(seg_retention))
        m4.metric("Average balance", f"{selected_view['Balance'].mean():,.2f}" if seg_customers else "—")
        st.write(
            f"{selected_segment} segment profile: average salary "
            f"{selected_view['EstimatedSalary'].mean():,.2f}, average credit score "
            f"{selected_view['CreditScore'].mean():,.1f}, and average product count "
            f"{selected_view['NumOfProducts'].mean():.2f}."
        )
    else:
        st.info("No customer-value segment records are available under the current filters.")

    st.markdown("**Age-cohort comparison**")
    age_view = view[view["AgeGroup"].notna()]
    if not age_view.empty:
        age_summary = (age_view.groupby("AgeGroup", observed=True)
            .agg(Customers=("Exited", "size"),
                 Exited=("Exited", "sum"),
                 ChurnRate=("Exited", lambda s: s.mean() * 100),
                 RetentionRate=("Exited", lambda s: (1 - s.mean()) * 100))
            .reset_index())
        show_table(age_summary)
        age_chart = px.bar(
            age_summary, x="AgeGroup", y="ChurnRate", text="ChurnRate",
            title="Observed churn by age cohort",
            labels={"AgeGroup":"Age cohort","ChurnRate":"Churn (%)"},
        )
        show_chart(apply_plotly_theme(age_chart))
    else:
        st.info("No valid age-cohort records are available under the current filters.")

    st.markdown("**Gender cohort monitoring**")
    gender_summary = (view.groupby("Gender", observed=True)
        .agg(Customers=("Exited", "size"),
             Exited=("Exited", "sum"),
             ChurnRate=("Exited", lambda s: s.mean() * 100),
             RetentionRate=("Exited", lambda s: (1 - s.mean()) * 100))
        .reset_index())
    if not gender_summary.empty:
        show_table(gender_summary)
        gender_chart = px.bar(
            gender_summary, x="Gender", y="ChurnRate", text="ChurnRate",
            title="Observed churn by recorded gender",
            labels={"Gender":"Recorded gender","ChurnRate":"Churn (%)"},
        )
        show_chart(apply_plotly_theme(gender_chart))
    else:
        st.info("No gender-cohort records are available under the current filters.")

    st.caption(
        "Interpretation guardrails: FinancialValueScore is a weighted percentile-rank proxy "
        "(50% balance, 30% estimated salary, 20% credit score), not customer lifetime value, "
        "profitability or an official bank tier. Age and gender comparisons are descriptive "
        "monitoring only and must not determine eligibility, pricing or differential treatment."
    )

    section(4,"Geography Analysis","Compare customer distribution, retention and engagement across represented countries.","Geography, Exited, Balance, IsActiveMember, NumOfProducts, AgeGroup.","Aggregate customers, exits, retention, churn, activity and average relationship measures by country after applying shared filters.","Country churn = country exits / country customers × 100; country retention = 100 − country churn.",view,"Geography","Country differences are descriptive. They may reflect customer mix or unobserved factors; do not infer a country-level cause.")

    section(5,"Gender Analysis","Compare customer population and churn outcomes by recorded gender.","Gender, Exited, Age, IsActiveMember.","Group by Gender; compute customer count and exited share; do not infer individual outcomes.","Gender churn = exits within gender / customers within gender × 100.",view,"Gender","Use subgroup differences for monitoring and further investigation, not for differential treatment of individual customers.")

    section(6,"Age Cohort Analysis","Identify age cohorts with different retention patterns.","Age, AgeGroup, Exited, Tenure, NumOfProducts.","Create fixed age bands 18–25, 26–35, 36–45, 46–55, 56–65 and 66+; exclude invalid age values from cohort calculations.","Age-band churn = exits in age band / customers in age band × 100.",view,"AgeGroup","Age bands can help describe portfolio composition. They should not be used as the sole basis for customer eligibility or treatment.")


with analysis_tabs[2]:
    st.markdown("### Engagement & Product Intelligence")
    st.caption("Explore recorded activity status, tenure, product-count depth and observed retention. These are descriptive signals; the source does not contain transaction, login, channel-use or named-product histories.")

    engagement_summary = (view.groupby("ActivityStatus", observed=True)
        .agg(Customers=("Exited", "size"),
             Exited=("Exited", "sum"),
             ChurnRate=("Exited", lambda s: s.mean() * 100),
             RetentionRate=("Exited", lambda s: (1 - s.mean()) * 100),
             AvgTenure=("Tenure", "mean"),
             AvgProducts=("NumOfProducts", "mean"),
             AvgEngagementScore=("EngagementScore", "mean"))
        .reindex(["Active", "Inactive"]).dropna(subset=["Customers"]).reset_index())
    if not engagement_summary.empty:
        st.markdown("**Engagement status performance**")
        show_table(engagement_summary)
        engagement_chart = px.bar(
            engagement_summary, x="ActivityStatus", y="ChurnRate",
            text="ChurnRate", title="Observed churn by activity status",
            labels={"ActivityStatus":"Recorded activity","ChurnRate":"Churn (%)"},
        )
        show_chart(apply_plotly_theme(engagement_chart))
        active_row = engagement_summary[engagement_summary["ActivityStatus"].eq("Active")]
        inactive_row = engagement_summary[engagement_summary["ActivityStatus"].eq("Inactive")]
        if not active_row.empty and not inactive_row.empty:
            churn_gap = float(inactive_row["ChurnRate"].iloc[0] - active_row["ChurnRate"].iloc[0])
            st.metric("Inactive vs active churn gap", f"{churn_gap:+.2f} percentage points")
    else:
        st.info("No engagement-status records are available under the current filters.")

    st.markdown("**Product-depth portfolio**")
    product_order = ["Single product", "Two products", "3+ products", "Unknown"]
    product_summary = (view.groupby("ProductDepth", observed=True)
        .agg(Customers=("Exited", "size"),
             Exited=("Exited", "sum"),
             ChurnRate=("Exited", lambda s: s.mean() * 100),
             RetentionRate=("Exited", lambda s: (1 - s.mean()) * 100),
             AvgTenure=("Tenure", "mean"),
             AvgBalance=("Balance", "mean"))
        .reindex(product_order).dropna(subset=["Customers"]).reset_index())
    if not product_summary.empty:
        show_table(product_summary)
        product_chart = px.bar(
            product_summary, x="ProductDepth", y="Customers",
            color="ChurnRate", text="Customers",
            title="Customer distribution by product depth",
            labels={"ProductDepth":"Product depth","Customers":"Customers","ChurnRate":"Churn (%)"},
        )
        show_chart(apply_plotly_theme(product_chart))
        available_depths = [name for name in product_order
                            if view["ProductDepth"].eq(name).any()]
        chosen_depth = st.radio(
            "Explore product depth",
            available_depths,
            horizontal=True,
            key="product_depth_deep_dive",
        )
        depth_view = view[view["ProductDepth"].eq(chosen_depth)]
        depth_count = len(depth_view)
        depth_churn = float(depth_view["Exited"].mean() * 100) if depth_count else 0.0
        d1, d2, d3, d4 = st.columns(4)
        d1.metric("Customers", f"{depth_count:,}")
        d2.metric("Exited", f"{int(depth_view['Exited'].sum()):,}")
        d3.metric("Churn", pct(depth_churn))
        d4.metric("Average products", f"{depth_view['NumOfProducts'].mean():.2f}" if depth_count else "—")
        st.write(
            f"{chosen_depth} cohort averages: tenure "
            f"{depth_view['Tenure'].mean():.2f} years, balance "
            f"{depth_view['Balance'].mean():,.2f}, and engagement score "
            f"{depth_view['EngagementScore'].mean():.2f}."
        )
    else:
        st.info("No product-depth records are available under the current filters.")

    st.caption(
        "EngagementScore = 50×activity flag + 10×min(product count, 3) + 2×tenure. "
        "It is an exploratory formula, not a validated engagement measure or churn probability. "
        "ProductDepth is based only on NumOfProducts; actual product names, combinations, "
        "usage and product profitability are not present in the source."
    )

    section(7,"Engagement Analysis","Assess the relationship between activity status, tenure, product depth and observed churn.","IsActiveMember, Tenure, NumOfProducts, Exited; derived EngagementScore.","Create Active/Inactive and product-depth groups. EngagementScore is a transparent exploratory formula, not a validated behavioural measure.","EngagementScore = 50×IsActiveMember + 10×min(NumOfProducts,3) + 2×Tenure.",view,"ActivityStatus","Inactive customers show disengagement signals in the available fields. The dataset lacks login, transaction and channel activity, so this is not a complete digital-engagement measure.")

    section(8,"Product Intelligence","Measure product-count distribution and churn by product depth.","NumOfProducts, Exited.","Group customers by number of products and add descriptive product-depth labels; actual product names are not supplied.","Product depth index = mean(NumOfProducts); product cohort churn = exits / customers × 100.",view,"ProductDepth","The source only gives a product count. It does not identify product types, combinations, usage or profitability.")


with analysis_tabs[3]:
    st.markdown("### Financial Profile & Relative Attribute Score Intelligence")
    st.caption("Financial measures describe customer-level balance, estimated salary and credit score in the selected population. They are not bank revenue, profit, assets or deposits.")

    financial_customers = len(view)
    if financial_customers:
        total_customer_balance = float(view["Balance"].sum())
        avg_customer_balance = float(view["Balance"].mean())
        median_customer_balance = float(view["Balance"].median())
        avg_estimated_salary = float(view["EstimatedSalary"].mean())
        avg_credit_score = float(view["CreditScore"].mean())
        fm1, fm2, fm3 = st.columns(3)
        fm1.metric("Total customer balances", f"{total_customer_balance:,.0f}")
        fm2.metric("Average customer balance", f"{avg_customer_balance:,.2f}")
        fm3.metric("Median customer balance", f"{median_customer_balance:,.2f}")
        fm4, fm5, fm6 = st.columns(3)
        fm4.metric("Average estimated salary", f"{avg_estimated_salary:,.2f}")
        fm5.metric("Average credit score", f"{avg_credit_score:,.1f}")
        fm6.metric("Customers analysed", f"{financial_customers:,}")

        financial_distribution = pd.DataFrame({
            "Measure":["Average balance","Median balance","Average estimated salary","Average credit score"],
            "Value":[avg_customer_balance,median_customer_balance,avg_estimated_salary,avg_credit_score],
        })
        st.markdown("**Financial profile summary**")
        show_table(financial_distribution)

        distribution_left, distribution_right = st.columns(2)
        with distribution_left:
            balance_fig = px.histogram(
                view, x="Balance", nbins=24,
                title="Customer balance distribution",
                labels={"Balance":"Customer balance","count":"Customers"},
            )
            show_chart(apply_plotly_theme(balance_fig))
        with distribution_right:
            salary_fig = px.histogram(
                view, x="EstimatedSalary", nbins=24,
                title="Estimated salary distribution",
                labels={"EstimatedSalary":"Estimated salary","count":"Customers"},
            )
            show_chart(apply_plotly_theme(salary_fig))
    else:
        st.info("No customer records are available for financial analysis under the current filters.")

    st.markdown("**Customer-value segment financial comparison**")
    financial_segment_view = view[view["CustomerValueSegment"].notna()]
    if not financial_segment_view.empty:
        financial_segment_summary = (financial_segment_view.groupby("CustomerValueSegment", observed=True)
            .agg(Customers=("Exited", "size"),
                 AvgBalance=("Balance", "mean"),
                 MedianBalance=("Balance", "median"),
                 AvgSalary=("EstimatedSalary", "mean"),
                 AvgCreditScore=("CreditScore", "mean"),
                 AvgFinancialValueScore=("FinancialValueScore", "mean"),
                 ChurnRate=("Exited", lambda s: s.mean() * 100))
            .reindex(["Low","Moderate","High","Premium"])
            .dropna(subset=["Customers"]).reset_index())
        show_table(financial_segment_summary)

        segment_balance_fig = px.bar(
            financial_segment_summary, x="CustomerValueSegment", y="AvgBalance",
            text="AvgBalance", title="Average customer balance by value segment",
            labels={"CustomerValueSegment":"Value segment","AvgBalance":"Average balance"},
        )
        show_chart(apply_plotly_theme(segment_balance_fig))
        segment_salary_fig = px.bar(
            financial_segment_summary, x="CustomerValueSegment", y="AvgSalary",
            text="AvgSalary", title="Average estimated salary by value segment",
            labels={"CustomerValueSegment":"Value segment","AvgSalary":"Average estimated salary"},
        )
        show_chart(apply_plotly_theme(segment_salary_fig))
    else:
        st.info("Customer-value segment comparison is unavailable for the current filtered population.")

    st.caption(
        "FinancialValueScore = 50% balance percentile rank + 30% estimated-salary percentile rank "
        "+ 20% credit-score percentile rank. Scores and quartile labels are calculated on the full "
        "loaded population, then filtered for this view. The score is sample-relative and may change "
        "when the reference population changes; tied scores can produce fewer than four distinct segments. "
        "This exploratory proxy is not customer lifetime value, contribution margin, profitability or an official bank tier. "
        "The source contains no account transactions, interest income, fees, servicing costs or product-level revenue."
    )

    def financial_extra():
        metrics = pd.DataFrame({"Measure":["Total customer balance","Average customer balance","Median customer balance","Average estimated salary","Average credit score"],
            "Value":[view["Balance"].sum(),view["Balance"].mean(),view["Balance"].median(),view["EstimatedSalary"].mean(),view["CreditScore"].mean()]})
        show_table(metrics)
    section(9,"Financial Overview","Describe customer-level balance, salary and credit-score distributions.","Balance, EstimatedSalary, CreditScore.","Calculate totals, means, medians and distribution summaries within the selected geography.","Average balance = sum(Balance)/customers; financial summary uses customer-level source fields.",view,interpretation="These are customer-level indicators only. They must not be presented as bank revenue, profit, assets, deposits or investment holdings.",extra=financial_extra)

    section(10,"Premium Intelligence","Examine higher customer-value segments and their observed churn.","Balance, EstimatedSalary, CreditScore, FinancialValueScore, CustomerValueSegment, Exited.","Calculate documented weighted percentile-rank score and equal-frequency quartiles on the currently loaded population.","FinancialValueScore = 0.50×rankpct(Balance) + 0.30×rankpct(EstimatedSalary) + 0.20×rankpct(CreditScore); qcut into four segments.",view,"CustomerValueSegment","The segment is a relative exploratory score, not verified profitability, customer lifetime value or an official bank tier.")

    section(11,"Relative Customer Attribute Score","Compare the financial-value score and customer-value segment distribution.","FinancialValueScore, CustomerValueSegment, Balance, EstimatedSalary, CreditScore, Exited.","Use the documented rank-based composite score and quartiles calculated once on the full loaded dataset; the global Geography filter then selects the relevant country slice without recalculating customer scores.","Financial value score = weighted average of percentile ranks (50% balance, 30% salary, 20% credit score).",view,"CustomerValueSegment","A higher score means a higher relative position on the selected customer attributes, not higher contribution margin or revenue.")


with analysis_tabs[4]:
    st.markdown("### Risk Signals & Retention Priorities")
    st.caption(
        "Portfolio-level monitoring built from observable fields. Cohorts below are calculated independently, "
        "so a customer can belong to more than one signal group; counts must not be added together."
    )

    risk_cohorts = [
        ("Inactive", view["IsActiveMember"].eq(0)),
        ("High-balance inactive", view["HighBalance"] & view["IsActiveMember"].eq(0)),
        ("Single product", view["NumOfProducts"].eq(1)),
        ("Three or more products", view["NumOfProducts"].ge(3)),
        ("Inactive + single product", view["IsActiveMember"].eq(0) & view["NumOfProducts"].eq(1)),
        ("High-balance active", view["HighBalance"] & view["IsActiveMember"].eq(1)),
    ]
    risk_rows = []
    for cohort_name, cohort_mask in risk_cohorts:
        cohort = view[cohort_mask]
        count = len(cohort)
        exits = int(cohort["Exited"].sum()) if count else 0
        risk_rows.append({
            "Risk signal": cohort_name,
            "Customers": count,
            "Exited": exits,
            "Observed churn (%)": round(exits / count * 100, 2) if count else np.nan,
            "Observed retention (%)": round((count - exits) / count * 100, 2) if count else np.nan,
        })
    risk_summary = pd.DataFrame(risk_rows)
    show_table(risk_summary)

    st.markdown("#### Risk benchmark & explainability")
    portfolio_churn = float(view["Exited"].mean() * 100) if len(view) else 0.0
    benchmark_rows = []
    for _, risk_row in risk_summary.iterrows():
        cohort_rate = risk_row["Observed churn (%)"]
        gap = float(cohort_rate - portfolio_churn) if pd.notna(cohort_rate) else np.nan
        benchmark_rows.append({
            "Risk signal": risk_row["Risk signal"],
            "Customers": int(risk_row["Customers"]),
            "Observed churn (%)": cohort_rate,
            "Portfolio churn (%)": round(portfolio_churn, 2),
            "Gap vs portfolio (pp)": round(gap, 2) if pd.notna(gap) else np.nan,
            "Exit concentration (%)": round(
                float(risk_row["Exited"]) / float(view["Exited"].sum()) * 100, 2
            ) if float(view["Exited"].sum()) > 0 else np.nan,
        })
    benchmark_df = pd.DataFrame(benchmark_rows).sort_values(
        "Gap vs portfolio (pp)", ascending=False, na_position="last"
    )
    show_table(benchmark_df)
    st.caption(
        "Gap = cohort observed churn minus overall filtered-portfolio churn, in percentage points. "
        "Exit concentration = exits in that cohort divided by all exits in the filtered view. "
        "Because signal cohorts overlap, exit-concentration percentages are not additive."
    )

    explainability = pd.DataFrame([
        {"Signal": "Inactive", "Transparent rule": "IsActiveMember = 0", "What it indicates": f"No active-member flag in the {reporting_period_label} snapshot."},
        {"Signal": "High-balance inactive", "Transparent rule": "HighBalance = True AND IsActiveMember = 0", "What it indicates": "Upper-quartile balance cohort with inactive status."},
        {"Signal": "Single product", "Transparent rule": "NumOfProducts = 1", "What it indicates": "One recorded product in the source snapshot."},
        {"Signal": "Three or more products", "Transparent rule": "NumOfProducts >= 3", "What it indicates": "Three or more recorded products; review service suitability, not assumed risk."},
        {"Signal": "Inactive + single product", "Transparent rule": "IsActiveMember = 0 AND NumOfProducts = 1", "What it indicates": "Combined disengagement and limited recorded product depth."},
        {"Signal": "High-balance active", "Transparent rule": "HighBalance = True AND IsActiveMember = 1", "What it indicates": "Upper-quartile balance cohort with active status."},
    ])
    show_table(explainability)

    st.markdown("#### Demographic & geographic outcome review")
    st.caption(
        "Descriptive outcome comparisons only. These summaries do not establish discrimination, "
        "fairness, causality or individual-level risk; small cohorts are suppressed."
    )
    fairness_rows = []
    for dimension, label in [
        ("Geography", "Geography"),
        ("Gender", "Gender"),
        ("AgeGroup", "Age cohort"),
    ]:
        grouped = view.groupby(dimension, observed=True, dropna=False)["Exited"].agg(
            Customers="size", Exited="sum", ChurnRate="mean"
        ).reset_index()
        for _, group_row in grouped.iterrows():
            count = int(group_row["Customers"])
            if count < 30:
                continue
            rate = float(group_row["ChurnRate"] * 100)
            fairness_rows.append({
                "Dimension": label,
                "Cohort": str(group_row[dimension]),
                "Customers": count,
                "Exited": int(group_row["Exited"]),
                "Observed churn (%)": round(rate, 2),
                "Gap vs portfolio (pp)": round(rate - portfolio_churn, 2),
            })
    fairness_df = pd.DataFrame(fairness_rows)
    if not fairness_df.empty:
        show_table(fairness_df)
    else:
        st.info("No demographic or geographic cohort meets the minimum display size of 30 customers.")
    st.caption(
        "Age, gender and geography are shown for aggregate monitoring and research transparency only. "
        "Do not use these group differences for eligibility, pricing, credit decisions or differential treatment."
    )

    st.markdown("#### Mutually exclusive risk-flag distribution")
    flag_summary = group_table(view, "RiskFlag").rename(columns={
        "RiskFlag": "Flag category",
        "ExitedCustomers": "Exited customers",
        "ChurnRate": "Observed churn (%)",
        "Retained": "Retained customers",
    })
    flag_summary = flag_summary[[
        "Flag category", "Customers", "Exited customers",
        "Retained customers", "Observed churn (%)"
    ]]
    show_table(flag_summary)
    flag_chart_data = flag_summary.sort_values("Customers", ascending=False)
    if not flag_chart_data.empty:
        flag_fig = px.bar(
            flag_chart_data,
            x="Flag category",
            y="Customers",
            color="Observed churn (%)",
            hover_data=["Exited customers", "Retained customers"],
            title="Customer distribution across exclusive risk-flag categories",
            color_continuous_scale=["#FCE7F3", "#F472B6", "#BE185D", "#831843"],
        )
        flag_fig.update_layout(xaxis_title="", yaxis_title="Customers")
        show_chart(apply_plotly_theme(flag_fig))
    st.caption(
        "RiskFlag is a mutually exclusive descriptive label. The 'Exited' category records an "
        "already-observed outcome and is not a forward-looking warning signal; the other labels "
        "are exploratory monitoring groups, not validated churn predictions."
    )

    risk_chart_data = risk_summary[risk_summary["Customers"].gt(0)].sort_values(
        "Observed churn (%)", ascending=False
    )
    if not risk_chart_data.empty:
        risk_fig = px.bar(
            risk_chart_data,
            x="Risk signal",
            y="Observed churn (%)",
            hover_data=["Customers", "Exited"],
            title="Observed churn across overlapping risk-signal cohorts",
            text="Observed churn (%)",
        )
        risk_fig.update_layout(xaxis_title="", yaxis_title="Observed churn (%)")
        risk_fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
        show_chart(apply_plotly_theme(risk_fig))
    else:
        st.info("Risk-signal cohorts are unavailable for the current filtered population.")

    st.markdown("#### Retention action prioritisation")
    st.caption("Suggested tests are hypotheses, not proven interventions. Prioritisation considers both cohort size and observed churn.")
    action_rows = [
        ("Inactive", "Service check-in; understand disengagement", "Reactivation and incremental retention"),
        ("High-balance inactive", "Permission-checked, service-led relationship review", "Retention uplift; complaints and opt-outs"),
        ("Single product", "Needs-based product-fit conversation; no forced cross-sell", "Suitable engagement; incremental retention"),
        ("Inactive + single product", "Small controlled pilot with a holdout group", "Treatment vs control retention difference"),
        ("Three or more products", "Review service experience and product suitability", "Service issues; complaints; retention"),
    ]
    action_df = pd.DataFrame(action_rows, columns=["Cohort","Suggested test","Measure"])
    action_df = action_df.merge(
        risk_summary[["Risk signal","Customers","Exited","Observed churn (%)"]],
        left_on="Cohort", right_on="Risk signal", how="left"
    ).drop(columns=["Risk signal"])
    show_table(action_df)

    st.markdown("#### Experiment measurement standard")
    experiment_checks = pd.DataFrame({
        "Measurement": [
            "Primary outcome", "Incrementality", "Customer safeguards",
            "Operational efficiency", "Decision rule"
        ],
        "Recommended approach": [
            "Compare retention/reactivation at a pre-defined follow-up window",
            "Randomly assign eligible customers to treatment and holdout groups",
            "Track complaints, opt-outs, contact permissions and suitability",
            "Track cost per incremental retained customer",
            "Scale only when uplift is credible and safeguards remain acceptable"
        ]
    })
    show_table(experiment_checks)
    st.caption(
        "Risk-signal cohorts overlap and are not additive. Observed churn is retrospective association, "
        "not a probability forecast or evidence that a signal caused exit. Do not use these indicators "
        "for credit eligibility, pricing, fraud, AML, regulatory grading or other adverse decisions."
    )

    section(12,"RSI Intelligence","Review the exploratory Relationship Strength Index and its association with churn.","IsActiveMember, NumOfProducts, RSI, Exited.","Reconstruct RSI from documented formula; do not invent historical RSI segment cut-points.","RSI = 60×IsActiveMember + 10×NumOfProducts.",view,"RSI","RSI is a simple proxy based on two fields. Historical RSI_Segment thresholds are unavailable, and the score is not a validated probability of retention.")

    def high_balance_extra():
        high = view[view["HighBalance"]]
        inactive = high[high["IsActiveMember"].eq(0)]
        a,b,c = st.columns(3)
        a.metric("Balance Q75 threshold", f"{q75:,.2f}")
        b.metric("High-balance customers", f"{len(high):,}")
        c.metric("High-balance inactive", f"{len(inactive):,}")
        show_table(pd.DataFrame({"Measure":["Inactive share among high-balance","Churn among high-balance inactive","High-balance inactive exits"],
            "Value":[pct((len(inactive)/len(high)*100) if len(high) else 0),pct(inactive["Exited"].mean()*100 if len(inactive) else 0),f"{int(inactive['Exited'].sum()):,}"]}))
    section(13,"High-Balance Risk","Detect customers in the upper balance quartile who are also inactive.","Balance, IsActiveMember, Exited.","Define high balance at the 75th percentile of the loaded source; calculate inactive share and churn among high-balance inactive customers.","High-balance disengagement = high-balance inactive customers / all high-balance customers × 100.",view,interpretation="This is a prioritization signal only. A high customer balance is not a bank asset, and inactivity does not prove intent to leave.",extra=high_balance_extra)

    section(14,"Credit Card Analysis","Measure card ownership penetration and compare churn by card ownership.","HasCrCard, Exited.","Treat HasCrCard as ownership (0/1), not card usage; compare cohort counts and churn.","Card ownership penetration = customers with HasCrCard=1 / all customers × 100.",view,"HasCrCard","The dataset has no transaction or card-spend history. Ownership must not be described as usage or product stickiness.")

    section(15,"Risk Intelligence","Summarize observable customer-level risk signals for monitoring.","Exited, IsActiveMember, Balance, NumOfProducts, CreditScore, Geography, Age.","Create transparent flags for exited, high-balance inactive, inactive and single-product records; do not present flags as causal or regulated risk grades.","Risk flags: Exited; High-balance inactive; Inactive; Single-product; otherwise Monitor.",view,"RiskFlag","These are descriptive monitoring flags, not credit default, fraud, AML, regulatory or institutional risk measures.")

    def strategy_extra():
        cohorts = [
            ("Inactive customers",view["IsActiveMember"].eq(0)),
            ("Single-product customers",view["NumOfProducts"].eq(1)),
            ("High-balance inactive",view["HighBalance"] & view["IsActiveMember"].eq(0)),
            ("All customers",pd.Series(True,index=view.index)),
        ]
        rows=[]
        for label,mask in cohorts:
            part=view[mask]
            rows.append({"Cohort":label,"Customers":len(part),"Exited":int(part["Exited"].sum()),
                         "ChurnRate":round(part["Exited"].mean()*100,2) if len(part) else np.nan})
        show_table(pd.DataFrame(rows))
    section(16,"Retention Strategy","Translate observed cohort patterns into testable, measurable retention priorities.","Activity, product count, balance, geography, age and Exited.","Rank descriptive cohorts by churn rate and size; propose controlled tests rather than claiming campaign impact.","Priority evidence = cohort size + observed churn rate; campaign uplift must be measured against a control group.",view,interpretation="Suggested actions: validate contact permissions; test a low-cost service check-in for inactive customers; review product-fit needs for single-product customers; use controlled holdout groups; measure incremental retention, cost per retained customer and complaints. No intervention effect can be claimed without a campaign experiment.",extra=strategy_extra)

    st.divider()
    st.caption("Methodology note: all metrics are descriptive and update with the geography filter. Customer-level records are processed in memory only; identifiers are never rendered. Derived scores are exploratory. This dashboard is not a bank balance sheet or a production decision system.")


# Reports are opened from the Reports item in the top banking navigation.
st.divider()
st.caption("Privacy boundary: customer-level records and direct identifiers are not displayed or exported. Direct identifiers such as CustomerId and Surname are excluded from the de-identified public source and are never written to this repository by dashboard processing. Research scores are exploratory and are not approved for automated customer decisions.")
