import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="European Bank | Basic Profile", page_icon="🏦", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
.stApp {background: radial-gradient(circle at 15% 0%, #172b46 0, #0b1220 38%, #080d17 100%); color:#eef4ff;}
.block-container {padding-top: 1.6rem; padding-bottom: 2rem; max-width: 1500px;}
[data-testid="stMetric"] {background:linear-gradient(145deg,#17263b,#101a2b); border:1px solid #263b57; padding:16px 18px; border-radius:14px;}
[data-testid="stMetricLabel"] {color:#9fb2ca !important;}
[data-testid="stMetricValue"] {color:#f3f7ff !important;}
.profile-card {background:linear-gradient(145deg,rgba(23,38,59,.95),rgba(13,23,38,.95)); border:1px solid #263b57; border-radius:15px; padding:18px; min-height:120px; margin-bottom:12px;}
.profile-card h4 {margin:0 0 8px 0; color:#dce9fa; font-size:1.02rem;}
.profile-card p {margin:0; color:#9fb2ca; font-size:.9rem;}
.eyebrow {letter-spacing:.16em; color:#77b7ff; font-size:.72rem; font-weight:700;}
.hero {padding:22px 24px; border:1px solid #29415f; border-radius:18px; background:linear-gradient(110deg,#142b47,#101b2d 65%,#18253a); margin-bottom:18px;}
.hero h1 {margin:5px 0 2px 0; font-size:2.2rem; color:#f4f8ff;}
.hero p {color:#a9bdd5; margin:0;}
.section-title {color:#e8f1ff; font-size:1.25rem; font-weight:700; padding:8px 0 12px 0;}
.note {color:#9fb2ca; font-size:.82rem;}
div[data-testid="stTabs"] button {color:#b8cbe2;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="eyebrow">BANKING INTELLIGENCE • BASIC PROFILE</div>
  <h1>EUROPEAN BANK</h1>
  <p>Customer and portfolio profile | Dataset year 2025 | 10,000 supplied customer records</p>
</div>
""", unsafe_allow_html=True)

st.warning("Scope note: This is an independent, data-driven educational profile. The supplied customer dataset does not establish the legal identity, ownership, licence, or full financial position of a real bank.")

# Executive snapshot
k1, k2, k3, k4 = st.columns(4)
k1.metric("Customer records", "10,000")
k2.metric("Historical retention", "79.63%", "7,963 records")
k3.metric("Historical exits", "20.37%", "2,037 records")
k4.metric("Average products held", "1.53")

st.markdown('<div class="section-title">01–10 | Basic Profile Sections</div>', unsafe_allow_html=True)
sections = [
    ("01", "Corporate / Dataset Identity", "Project label: European Bank • Observation year: 2025 • Analytical population: 10,000 records. Legal company details are not in the supplied data."),
    ("02", "Business Overview", "The dataset supports analysis of customer relationships, product count, balances, salary estimates, activity and historical exits. It does not document the bank’s actual operating model."),
    ("03", "Products & Services", "Available measure: number of products held per customer; average 1.53. Product names, product combinations and actual usage are not supplied."),
    ("04", "Customer Profile", "10,000 records • 5,151 active (51.51%) • 4,849 inactive (48.49%) • 7,963 not exited (79.63%) • 2,037 exited (20.37%)."),
    ("05", "Geographical Presence", "Customer records are represented across France, Germany and Spain. This is dataset geography, not proof of branch or legal operating presence."),
    ("06", "Financial Overview", "Customer-level fields include balance and estimated salary. Bank-level assets, liabilities, revenue, expenses, capital and net profit are not available."),
    ("07", "Risk Profile", "Historical churn and activity status are available for descriptive risk screening. No validated default, NPL, liquidity, market-risk or capital-adequacy measures are supplied."),
    ("08", "Operational Overview", "Employee count, branches, ATMs, transaction volumes, service levels and operating costs are not present in the dataset."),
    ("09", "Market Position", "Market share, competitor data, market ranking and brand metrics are not present in the dataset."),
    ("10", "Investment Overview", "Valuation, share price, dividend, cash flows and audited financial statements are not present. Investment attractiveness cannot be assessed from this customer file alone.")
]
for left, right in zip(sections[::2], sections[1::2]):
    c1, c2 = st.columns(2)
    for c, item in ((c1,left),(c2,right)):
        with c:
            st.markdown(f'<div class="profile-card"><h4>{item[0]} · {item[1]}</h4><p>{item[2]}</p></div>', unsafe_allow_html=True)

st.divider()
st.markdown('<div class="section-title">04–05 | Customer & Geographic Intelligence</div>', unsafe_allow_html=True)
left, right = st.columns(2)
with left:
    activity = pd.DataFrame({"Status":["Active","Inactive"],"Customers":[5151,4849]})
    fig = px.pie(activity, names="Status", values="Customers", hole=.62, title="Customer activity mix",
                 color_discrete_sequence=["#48a9ff","#f0a44b"])
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#e8f1ff",
                      legend_title_text="",margin=dict(t=55,b=10,l=10,r=10))
    st.plotly_chart(fig, use_container_width=True)
with right:
    geo = pd.DataFrame({"Country":["France","Germany","Spain"],"Customers":[5014,2509,2477]})
    fig = px.bar(geo, x="Country", y="Customers", title="Customer records by geography",
                 color="Country", color_discrete_sequence=["#4aa8ff","#8c78e8","#45c6a5"], text_auto=",")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#e8f1ff",
                      showlegend=False,margin=dict(t=55,b=10,l=10,r=10))
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#263b57")
    st.plotly_chart(fig, use_container_width=True)

st.markdown('<div class="section-title">07 | Historical Retention Risk Signals</div>', unsafe_allow_html=True)
r1, r2, r3 = st.columns(3)
r1.metric("Active customer churn", "14.27%", "735 / 5,151")
r2.metric("Inactive customer churn", "26.85%", "1,302 / 4,849")
r3.metric("Activity-group churn gap", "12.58 pp", "Inactive minus active")
st.caption("These are retrospective descriptive rates, not predictions or causal findings.")

st.markdown('<div class="section-title">06 | Customer-Level Financial Indicators</div>', unsafe_allow_html=True)
f1, f2, f3 = st.columns(3)
f1.metric("Total customer balances", "764.86M", "Dataset currency not specified")
f2.metric("Average customer balance", "76,485.89")
f3.metric("Median customer balance", "97,198.54")
st.caption("These are sums and statistics of customer balance records, not the bank’s total assets, deposits, or audited financial results.")

with st.expander("Data coverage & limitations"):
    st.write("Source dataset: 10,000 rows × 14 original columns; 0 missing cells; 0 duplicate rows; 0 duplicate CustomerId values. The analytical master contains 10,000 rows × 19 columns.")
    st.write("Not available: legal entity identifiers, ownership, headquarters, licence, regulator, branches, employees, product names, transactions, bank financial statements, market share, valuation and dividend history.")

st.caption("EUROPEAN BANK • BASIC PROFILE DASHBOARD • Built only from supplied project data")
