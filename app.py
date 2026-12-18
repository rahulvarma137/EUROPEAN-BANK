"""European Bank: single-page, evidence-led 16-point analytical dashboard."""
from __future__ import annotations

from pathlib import Path
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="European Bank | Executive Intelligence", page_icon="🏦", layout="wide")

REQUIRED = [
    "Year", "CustomerId", "Surname", "CreditScore", "Geography", "Gender",
    "Age", "Tenure", "Balance", "NumOfProducts", "HasCrCard",
    "IsActiveMember", "EstimatedSalary", "Exited",
]
NUMERIC = ["CreditScore", "Age", "Tenure", "Balance", "NumOfProducts",
           "HasCrCard", "IsActiveMember", "EstimatedSalary", "Exited"]

st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp { background: radial-gradient(ellipse at 15% 0%, #172c45 0%, #0a1423 42%, #07101b 100%); color:#e8eef7; }
.block-container { max-width: 1500px; padding-top: 1.6rem; padding-bottom: 3rem; }
[data-testid="stMetric"] { background:linear-gradient(145deg,#14263b,#0d1a2a); border:1px solid #29435f; padding:16px; border-radius:14px; }
[data-testid="stExpander"] { border:1px solid #29435f; border-radius:12px; background:rgba(15,31,49,.72); margin-bottom:10px; }
h1,h2,h3 { color:#f1f6ff !important; }
small, .stCaption { color:#9eb1c9 !important; }
div[data-testid="stDataFrame"] { border:1px solid #29435f; border-radius:10px; }
</style>
""", unsafe_allow_html=True)

def load_data(uploaded):
    if uploaded is not None:
        return pd.read_csv(uploaded)
    candidates = [Path("data/European_Bank.csv"), Path("European_Bank.csv"), Path("data/european_bank.csv")]
    for path in candidates:
        if path.exists():
            return pd.read_csv(path)
    return None

def prepare(source):
    missing = [c for c in REQUIRED if c not in source.columns]
    if missing:
        raise ValueError("Required source columns are missing: " + ", ".join(missing))
    if len(source.columns) != 14:
        raise ValueError(f"Expected exactly 14 original columns; received {len(source.columns)}.")
    df = source.copy()
    if df.isna().any().any():
        raise ValueError("Source contains missing values; resolve them before analysis.")
    if df.duplicated().any():
        raise ValueError("Source contains duplicate rows; resolve them before analysis.")
    if df["CustomerId"].duplicated().any():
        raise ValueError("CustomerId values must be unique.")
    if set(df["Year"].unique()) != {2025}:
        raise ValueError("This dashboard expects the 2025 source cohort only.")
    for col in NUMERIC:
        converted = pd.to_numeric(df[col], errors="coerce")
        if converted.isna().any() or not np.isfinite(converted.to_numpy(dtype=float)).all():
            raise ValueError(f"Column {col} contains non-numeric or non-finite values.")
        df[col] = converted
    for col in ["HasCrCard", "IsActiveMember", "Exited"]:
        if not set(df[col].unique()).issubset({0, 1}):
            raise ValueError(f"Column {col} must contain only 0/1 values.")
    df["AgeGroup"] = pd.cut(df["Age"], [0,25,35,45,55,65,np.inf],
                            labels=["18–25","26–35","36–45","46–55","56–65","66+"], include_lowest=True)
    df["ActivityStatus"] = np.where(df["IsActiveMember"].eq(1), "Active", "Inactive")
    df["ExitStatus"] = np.where(df["Exited"].eq(1), "Exited", "Retained")
    df["ProductDepth"] = np.select(
        [df["NumOfProducts"].eq(1), df["NumOfProducts"].eq(2), df["NumOfProducts"].ge(3)],
        ["Single product", "Two products", "3+ products"], default="Unknown")
    # These formulas are explicitly documented in the repository's feature revalidation.
    df["FinancialValueScore"] = (
        .50 * df["Balance"].rank(pct=True, method="average")
        + .30 * df["EstimatedSalary"].rank(pct=True, method="average")
        + .20 * df["CreditScore"].rank(pct=True, method="average")
    )
    df["RSI"] = 60 * df["IsActiveMember"] + 10 * df["NumOfProducts"]
    df["EngagementScore"] = (
        50 * df["IsActiveMember"] + 10 * df["NumOfProducts"].clip(upper=3) + 2 * df["Tenure"]
    )
    segment_codes = pd.qcut(df["FinancialValueScore"], 4, labels=False, duplicates="drop")
    segment_count = int(segment_codes.max()) + 1 if segment_codes.notna().any() else 0
    segment_names = ["Low", "Moderate", "High", "Premium"][:segment_count]
    df["CustomerValueSegment"] = segment_codes.map(
        {i: name for i, name in enumerate(segment_names)}
    )
    q75 = df["Balance"].quantile(.75)
    df["HighBalance"] = df["Balance"].ge(q75)
    df["RiskFlag"] = np.select(
        [df["Exited"].eq(1), df["IsActiveMember"].eq(0) & df["HighBalance"],
         df["IsActiveMember"].eq(0), df["NumOfProducts"].eq(1)],
        ["Exited", "High-balance inactive", "Inactive", "Single-product"], default="Monitor")
    return df, q75

def pct(x):
    return f"{x:.2f}%"

def group_table(df, col):
    return (df.groupby(col, observed=True, dropna=False)["Exited"]
            .agg(Customers="size", Exited="sum", ChurnRate="mean")
            .assign(Retained=lambda x: x["Customers"]-x["Exited"],
                    ChurnRate=lambda x: (x["ChurnRate"]*100).round(2))
            .reset_index().rename(columns={"Exited":"ExitedCustomers"}))

def show_table(data):
    st.dataframe(data, use_container_width=True, hide_index=True)

def chart_group(data, category, title):
    if len(data) == 0:
        st.info("No records available for this selection.")
        return
    fig = px.bar(data, x=category, y="Customers", color="ChurnRate",
                 color_continuous_scale="Tealgrn", hover_data=["ExitedCustomers","Retained"],
                 title=title, template="plotly_dark")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=10,r=10,t=55,b=10), coloraxis_colorbar_title="Churn %")
    st.plotly_chart(fig, use_container_width=True)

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
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("**Key Findings**")
            st.write(f"Customers in view: {len(df):,}; exited: {int(df['Exited'].sum()):,}; retained: {int((df['Exited'] == 0).sum()):,}.")
        st.markdown("**Business Interpretation**")
        st.write(interpretation or "This is a descriptive association in the available 2025 customer sample; it does not establish causality or prove why a customer exited.")

st.title("EUROPEAN BANK")
st.subheader("Executive Analytical Intelligence Report")
st.caption("Customer Engagement & Product Utilization Analytics | Reporting year: 2025")
uploaded = st.file_uploader("Load approved European_Bank.csv (14 original columns)", type=["csv"])
data = load_data(uploaded)
if data is None:
    st.warning("Dataset not found. Upload the approved European_Bank.csv to load the 16-point analysis. Customer-level data stays in memory and is never written to this repository.")
    st.markdown("**Expected source fields:** Year, CustomerId, Surname, CreditScore, Geography, Gender, Age, Tenure, Balance, NumOfProducts, HasCrCard, IsActiveMember, EstimatedSalary, Exited.")
    st.stop()
try:
    df, q75 = prepare(data)
except Exception as exc:
    st.error(f"Dataset validation failed: {exc}")
    st.stop()

# Data-quality gate before displaying analytical outputs.
checks = {
    "10,000 rows": len(df) == 10_000,
    "14 source columns": len(data.columns) == 14,
    "No missing cells": int(data.isna().sum().sum()) == 0,
    "No duplicate rows": int(data.duplicated().sum()) == 0,
    "Unique customer IDs": not data["CustomerId"].duplicated().any(),
    "Year is 2025": set(data["Year"].dropna().unique()) == {2025},
    "Binary fields valid": all(set(data[c].dropna().unique()).issubset({0,1}) for c in ["HasCrCard","IsActiveMember","Exited"]),
}
with st.expander("Dataset validation and scope", expanded=False):
    show_table(pd.DataFrame({"Validation":list(checks.keys()),"Pass":[ "PASS" if v else "CHECK" for v in checks.values()]}))
    st.caption("Source fields are preserved. CustomerId and Surname are used only for structural validation and are never displayed.")
    if not all(checks.values()):
        st.warning("One or more expected quality checks did not pass. Review the source before interpreting results.")

countries = ["All countries"] + sorted(df["Geography"].dropna().astype(str).unique().tolist())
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

n = len(view)
churn = view["Exited"].mean()*100
retention = 100-churn
c1,c2,c3,c4,c5 = st.columns(5)
c1.metric("Customers", f"{n:,}")
c2.metric("Retention Rate", pct(retention))
c3.metric("Churn Rate", pct(churn))
c4.metric("Active Customers", f"{int(view['IsActiveMember'].sum()):,}")
c5.metric("Avg. Products", f"{view['NumOfProducts'].mean():.2f}")
st.caption(f"Current view: {selected} | Engagement: {engagement_filter} | Product range: {product_min}–{product_max}. All values update with filters; financial fields are customer-level attributes.")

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
    active_ret = 1 - view.loc[view["IsActiveMember"].eq(1), "Exited"].mean() if view["IsActiveMember"].eq(1).any() else np.nan
    inactive_ret = 1 - view.loc[view["IsActiveMember"].eq(0), "Exited"].mean() if view["IsActiveMember"].eq(0).any() else np.nan
    st.metric("Engagement Retention Ratio (active retention ÷ inactive retention)",
              f"{active_ret / inactive_ret:.3f}" if pd.notna(active_ret) and pd.notna(inactive_ret) and inactive_ret else "N/A")
    st.caption("Operational definition: active-customer retention rate divided by inactive-customer retention rate. Above 1 means the active cohort has higher observed retention.")
with module_tabs[1]:
    st.markdown("**Product utilization impact analysis**")
    product_table = group_table(view, "NumOfProducts")
    show_table(product_table)
    chart_group(product_table, "NumOfProducts", "Customer count and churn by product count")
    retained_depth = view.loc[view["Exited"].eq(0), "NumOfProducts"].mean()
    exited_depth = view.loc[view["Exited"].eq(1), "NumOfProducts"].mean()
    st.metric("Product Depth Index (retained avg. products ÷ exited avg. products)",
              f"{retained_depth / exited_depth:.3f}" if pd.notna(retained_depth) and pd.notna(exited_depth) and exited_depth else "N/A")
    st.caption("Operational definition: mean product count among retained customers divided by mean product count among exited customers. Product names and actual usage are not present in the source.")
with module_tabs[2]:
    st.markdown("**High-value disengaged customer detector**")
    high_value = view["FinancialValueScore"].ge(view["FinancialValueScore"].quantile(.75))
    at_risk = view[high_value & view["IsActiveMember"].eq(0)]
    high_value_count = int(high_value.sum())
    disengagement = len(at_risk) / high_value_count * 100 if high_value_count else 0
    a,b,c = st.columns(3)
    a.metric("Upper-quartile value customers", f"{high_value_count:,}")
    b.metric("Inactive upper-quartile customers", f"{len(at_risk):,}")
    c.metric("High-value disengagement", pct(disengagement))
    st.caption("Value score is the documented exploratory weighted percentile-rank score. The detector shows aggregate counts only; no customer identifiers are displayed.")
with module_tabs[3]:
    st.markdown("**Retention strength scoring panels**")
    card_ret = 1 - view.loc[view["HasCrCard"].eq(1), "Exited"].mean() if view["HasCrCard"].eq(1).any() else np.nan
    no_card_ret = 1 - view.loc[view["HasCrCard"].eq(0), "Exited"].mean() if view["HasCrCard"].eq(0).any() else np.nan
    card_impact = (card_ret - no_card_ret) * 100 if pd.notna(card_ret) and pd.notna(no_card_ret) else np.nan
    a,b,c = st.columns(3)
    a.metric("Average Relationship Strength Index", f"{view['RSI'].mean():.2f}")
    b.metric("Card ownership retention impact", f"{card_impact:+.2f} pp" if pd.notna(card_impact) else "N/A")
    c.metric("Average Engagement Score", f"{view['EngagementScore'].mean():.2f}")
    st.caption("Operational definition for card stickiness: card-owner retention rate minus non-owner retention rate, in percentage points. Card ownership is not card usage. RSI uses the documented formula in this dashboard.")

st.markdown("### 16-Point Analytical Detail")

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

section(4,"Geography Analysis","Compare customer distribution and churn across represented countries.","Geography, Exited, Balance, IsActiveMember.","Group by country; retain customer count, exits, retention and churn rates.","Country churn = country exits / country customers × 100.",view,"Geography","Country differences are descriptive. They may reflect customer mix or unobserved factors; do not infer a country-level cause.")

section(5,"Gender Analysis","Compare customer population and churn outcomes by recorded gender.","Gender, Exited, Age, IsActiveMember.","Group by Gender; compute customer count and exited share; do not infer individual outcomes.","Gender churn = exits within gender / customers within gender × 100.",view,"Gender","Use subgroup differences for monitoring and further investigation, not for differential treatment of individual customers.")

section(6,"Age Cohort Analysis","Identify age cohorts with different retention patterns.","Age, AgeGroup, Exited, Tenure, NumOfProducts.","Create fixed age bands 18–25, 26–35, 36–45, 46–55, 56–65 and 66+; exclude invalid age values from cohort calculations.","Age-band churn = exits in age band / customers in age band × 100.",view,"AgeGroup","Age bands can help describe portfolio composition. They should not be used as the sole basis for customer eligibility or treatment.")

section(7,"Engagement Analysis","Assess the relationship between activity status, tenure, product depth and observed churn.","IsActiveMember, Tenure, NumOfProducts, Exited; derived EngagementScore.","Create Active/Inactive and product-depth groups. EngagementScore is a transparent exploratory formula, not a validated behavioural measure.","EngagementScore = 50×IsActiveMember + 10×min(NumOfProducts,3) + 2×Tenure.",view,"ActivityStatus","Inactive customers show disengagement signals in the available fields. The dataset lacks login, transaction and channel activity, so this is not a complete digital-engagement measure.")

section(8,"Product Intelligence","Measure product-count distribution and churn by product depth.","NumOfProducts, Exited.","Group customers by number of products and add descriptive product-depth labels; actual product names are not supplied.","Product depth index = mean(NumOfProducts); product cohort churn = exits / customers × 100.",view,"ProductDepth","The source only gives a product count. It does not identify product types, combinations, usage or profitability.")

def financial_extra():
    metrics = pd.DataFrame({"Measure":["Total customer balance","Average customer balance","Median customer balance","Average estimated salary","Average credit score"],
        "Value":[view["Balance"].sum(),view["Balance"].mean(),view["Balance"].median(),view["EstimatedSalary"].mean(),view["CreditScore"].mean()]})
    show_table(metrics)
section(9,"Financial Overview","Describe customer-level balance, salary and credit-score distributions.","Balance, EstimatedSalary, CreditScore.","Calculate totals, means, medians and distribution summaries within the selected geography.","Average balance = sum(Balance)/customers; financial summary uses customer-level source fields.",view,interpretation="These are customer-level indicators only. They must not be presented as bank revenue, profit, assets, deposits or investment holdings.",extra=financial_extra)

section(10,"Premium Intelligence","Examine higher customer-value segments and their observed churn.","Balance, EstimatedSalary, CreditScore, FinancialValueScore, CustomerValueSegment, Exited.","Calculate documented weighted percentile-rank score and equal-frequency quartiles on the currently loaded population.","FinancialValueScore = 0.50×rankpct(Balance) + 0.30×rankpct(EstimatedSalary) + 0.20×rankpct(CreditScore); qcut into four segments.",view,"CustomerValueSegment","The segment is a relative exploratory score, not verified profitability, customer lifetime value or an official bank tier.")

section(11,"Customer Value","Compare the financial-value score and customer-value segment distribution.","FinancialValueScore, CustomerValueSegment, Balance, EstimatedSalary, CreditScore, Exited.","Use the documented rank-based composite score and quartiles calculated once on the full loaded dataset; the global Geography filter then selects the relevant country slice without recalculating customer scores.","Financial value score = weighted average of percentile ranks (50% balance, 30% salary, 20% credit score).",view,"CustomerValueSegment","A higher score means a higher relative position on the selected customer attributes, not higher contribution margin or revenue.")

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
