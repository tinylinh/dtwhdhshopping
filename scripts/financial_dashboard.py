import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Monthly Financial Dashboard", layout="wide")
st.title("📊 Monthly Financial Dashboard")
st.markdown("**May 2019-20** | Selected Month: **MAY**")

# --------------------- KPI Row ---------------------
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(label="Revenue", value="8,591", delta="94.1% of Target", delta_color="normal")
with col2:
    st.metric(label="Gross Profit", value="2,378", delta="80.5% of Target", delta_color="normal")
with col3:
    st.metric(label="Inventory", value="9,876", delta="105.3% of Target", delta_color="inverse")
with col4:
    st.metric(label="Accounts Receivable", value="7,732", delta="84.1% of Target", delta_color="normal")
with col5:
    st.metric(label="Current Ratio", value="1.8", delta="111.1% Change from Last Year", delta_color="normal")

st.markdown("---")

# --------------------- Middle Row: Profit & Expense Gauges + Bar ---------------------
col1, col2, col3 = st.columns([2,2,3])

with col1:
    st.subheader("Operating Profit (EBIT)")
    st.metric(label="Operating Profit (EBIT)", value="1,200", delta="8.2% Change from Last Year")

    st.subheader("Net Profit Before Tax")
    st.metric(label="Net Profit Before Tax", value="857", delta="54.6% Change from Last Year")

with col2:
    # Gauge for Net Profit Margin
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = 10.0,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Net Profit Margin %"},
        delta = {'reference': 16.9, 'relative': False},
        gauge = {
            'axis': {'range': [None, 30]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 10], 'color': "lightgray"},
                {'range': [10, 20], 'color': "gray"}],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 16.9}}))
    fig_gauge.update_layout(height=300)
    st.plotly_chart(fig_gauge, use_container_width=True)

with col3:
    st.subheader("Operating Expense Details")
    expenses = pd.DataFrame({
        "Category": ["Employee Exp", "Admin Exp", "Marketing Exp", "Selling Exp", "Other Exp"],
        "Actual": [1.53, 1.03, 0.78, 0.68, 0.53],
        "Target": [1.61, 1.10, 0.85, 0.72, 0.58]
    })
    fig_exp = go.Figure()
    fig_exp.add_trace(go.Bar(x=expenses["Category"], y=expenses["Actual"], name="Actual", marker_color="blue"))
    fig_exp.add_trace(go.Bar(x=expenses["Category"], y=expenses["Target"], name="Target", marker_color="lightblue"))
    fig_exp.update_layout(barmode="group", height=300)
    st.plotly_chart(fig_exp, use_container_width=True)

st.markdown("---")

# --------------------- Bottom Row: CCC + Income Statement ---------------------
col1, col2 = st.columns([3,2])

with col1:
    st.subheader("Cash Conversion Cycle (CCC) Trend")
    ccc_data = pd.DataFrame({
        "Month": ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May"],
        "DIO": [65, 62, 68, 70, 72, 75, 73, 70, 68, 66, 65],
        "DSO": [45, 44, 46, 48, 50, 52, 51, 49, 47, 46, 45],
        "DPO": [35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45],
    })
    fig_ccc = go.Figure()
    fig_ccc.add_trace(go.Bar(x=ccc_data["Month"], y=ccc_data["DIO"], name="DIO (Days)", marker_color="pink"))
    fig_ccc.add_trace(go.Bar(x=ccc_data["Month"], y=ccc_data["DSO"], name="DSO (Days)", marker_color="lightblue"))
    fig_ccc.add_trace(go.Bar(x=ccc_data["Month"], y=ccc_data["DPO"], name="DPO (Days)", marker_color="lightgreen"))
    fig_ccc.add_trace(go.Scatter(x=ccc_data["Month"], y=ccc_data["DIO"] + ccc_data["DSO"] - ccc_data["DPO"], 
                                 mode="lines+markers", name="CCC (Days)", line=dict(color="red", width=4)))
    fig_ccc.update_layout(barmode="stack", height=400)
    st.plotly_chart(fig_ccc, use_container_width=True)

with col2:
    st.subheader("Income Statement - MAY, 2019-20")
    income = pd.DataFrame({
        "Item": ["Revenue", "Cost of Goods Sold", "Gross Profit", "Total Operating Expenses", "Operating Profit (EBIT)", "Other Non-Operating Income/(Expense)", "Finance Expense", "Net Profit Before Tax", "Net Profit Margin"],
        "Actual": [8591, 6213, 2378, 1178, 1200, 84, 427, 857, "10.0%"],
        "Target": [9128, 6158, 2970, 1059, 1911, 61, 403, 1569, "17.2%"],
        "Last Year": [9293, 6260, 3033, 1117, 1916, 57, 600, 1373, "18.9%"]
    })
    st.table(
    income.style
    .format({"Actual": "£{:,}", "Target": "£{:,}", "Last Year": "£{:,}"})
    .format({"Net Profit Margin": "{}"})  # Giữ nguyên % không format số
)

st.success("Financial Dashboard hoàn tất – Thiết kế theo Biz Infograph template!")