
import streamlit as st
import pandas as pd
import plotly.express as px

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Business KPI Dashboard",
    page_icon="📊",
    layout="wide"
)

# LOAD DATA
@st.cache_data
def load_data():
    return pd.read_csv("customer_churn_sample.csv")

df = load_data()

# TITLE
st.title("📊 Business KPI Dashboard")
st.markdown(
    "Analyze customer churn, retention, revenue risk "
    "and customer segments."
)

# SIDEBAR FILTERS
st.sidebar.header("Dashboard Filters")

contract_options = sorted(df["ContractType"].dropna().unique())
payment_options = sorted(df["PaymentMethod"].dropna().unique())

selected_contracts = st.sidebar.multiselect(
    "Select Contract Type",
    contract_options,
    default=contract_options
)

selected_payments = st.sidebar.multiselect(
    "Select Payment Method",
    payment_options,
    default=payment_options
)

min_tenure = int(df["TenureMonths"].min())
max_tenure = int(df["TenureMonths"].max())

selected_tenure = st.sidebar.slider(
    "Select Tenure Range (Months)",
    min_value=min_tenure,
    max_value=max_tenure,
    value=(min_tenure, max_tenure)
)

# APPLY FILTERS
filtered_df = df[
    (df["ContractType"].isin(selected_contracts)) &
    (df["PaymentMethod"].isin(selected_payments)) &
    (df["TenureMonths"].between(
        selected_tenure[0], selected_tenure[1]
    ))
].copy()

st.sidebar.success(
    f"{len(filtered_df)} customers selected"
)

# KPI CALCULATIONS
total_customers = len(filtered_df)

if total_customers > 0:
    churned = (filtered_df["Churn"] == "Yes").sum()
    retained = (filtered_df["Churn"] == "No").sum()

    churn_rate = churned / total_customers * 100
    retention_rate = retained / total_customers * 100

    revenue_at_risk = filtered_df.loc[
        filtered_df["Churn"] == "Yes",
        "MonthlyCharges"
    ].sum()

    avg_tenure = filtered_df["TenureMonths"].mean()
else:
    churned = 0
    retained = 0
    churn_rate = 0
    retention_rate = 0
    revenue_at_risk = 0
    avg_tenure = 0

# KPI CARDS
st.subheader("Business Performance KPIs")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Customers", total_customers)
c2.metric("Churn Rate", f"{churn_rate:.2f}%")
c3.metric("Retention Rate", f"{retention_rate:.2f}%")
c4.metric("Average Tenure", f"{avg_tenure:.1f} Months")

st.metric(
    "Monthly Revenue at Risk",
    f"{revenue_at_risk:,.2f}"
)

# CHECK FILTERED DATA
if filtered_df.empty:
    st.warning("No customers match the selected filters.")
    st.stop()

# CHART 1: CHURN VS RETENTION
st.subheader("1. Customer Churn vs Retention")

churn_data = (
    filtered_df["Churn"]
    .value_counts()
    .reindex(["No", "Yes"], fill_value=0)
    .rename_axis("Customer Status")
    .reset_index(name="Customers")
)

fig1 = px.pie(
    churn_data,
    names="Customer Status",
    values="Customers",
    hole=0.5,
    color="Customer Status",
    color_discrete_map={
        "No": "#0072B2",
        "Yes": "#E69F00"
    },
    title="Churn and Retention Distribution"
)

fig1.update_traces(textinfo="label+percent+value")
st.plotly_chart(fig1, use_container_width=True)

# CHART 2: CHURN BY CONTRACT
st.subheader("2. Churn by Contract Type")

contract_data = (
    filtered_df.groupby(["ContractType", "Churn"])
    .size()
    .reset_index(name="Customers")
)

fig2 = px.bar(
    contract_data,
    x="ContractType",
    y="Customers",
    color="Churn",
    barmode="group",
    color_discrete_map={
        "No": "#0072B2",
        "Yes": "#E69F00"
    },
    title="Customer Churn by Contract"
)

st.plotly_chart(fig2, use_container_width=True)

# CHART 3: CHURN BY PAYMENT
st.subheader("3. Churn by Payment Method")

payment_data = (
    filtered_df.groupby(["PaymentMethod", "Churn"])
    .size()
    .reset_index(name="Customers")
)

fig3 = px.bar(
    payment_data,
    x="PaymentMethod",
    y="Customers",
    color="Churn",
    barmode="group",
    color_discrete_map={
        "No": "#0072B2",
        "Yes": "#E69F00"
    },
    title="Churn by Payment Method"
)

st.plotly_chart(fig3, use_container_width=True)

# CHART 4: TENURE DISTRIBUTION
st.subheader("4. Customer Tenure Distribution")

fig4 = px.histogram(
    filtered_df,
    x="TenureMonths",
    color="Churn",
    nbins=8,
    barmode="overlay",
    color_discrete_map={
        "No": "#0072B2",
        "Yes": "#E69F00"
    },
    title="Customer Tenure Analysis"
)

st.plotly_chart(fig4, use_container_width=True)

# CHART 5: REVENUE AT RISK
st.subheader("5. Revenue at Risk by Contract")

risk_data = (
    filtered_df[filtered_df["Churn"] == "Yes"]
    .groupby("ContractType")["MonthlyCharges"]
    .sum()
    .reset_index()
)

fig5 = px.bar(
    risk_data,
    x="ContractType",
    y="MonthlyCharges",
    title="Monthly Revenue at Risk by Contract",
    color="MonthlyCharges",
    color_continuous_scale="Blues"
)

st.plotly_chart(fig5, use_container_width=True)

# CUSTOMER SEGMENTS
st.subheader("6. Customer Segments")

segment_data = (
    filtered_df.groupby("SubscriptionType")
    .size()
    .reset_index(name="Customers")
)

fig6 = px.bar(
    segment_data,
    x="SubscriptionType",
    y="Customers",
    color="SubscriptionType",
    title="Customers by Subscription Type"
)

st.plotly_chart(fig6, use_container_width=True)

# BUSINESS INSIGHTS
st.subheader("7. Business Insights")

st.write(
    f"- Total customers analyzed: {total_customers}"
)
st.write(
    f"- Customers who churned: {churned}"
)
st.write(
    f"- Customers retained: {retained}"
)
st.write(
    f"- Monthly revenue at risk: {revenue_at_risk:.2f}"
)
st.write(
    f"- Average customer tenure: {avg_tenure:.1f} months"
)

# FOOTER
st.divider()
st.caption("Business KPI Dashboard | Data Analytics Project")
