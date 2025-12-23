import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
from datetime import datetime
from utils.load_css import load_css   # ✅ THÊM

st.set_page_config(
    page_title="Sales Analysis",
    page_icon="📈",
    layout="wide"
)

load_css()   # ✅ THÊM

load_dotenv()
engine = create_engine(f'postgresql://{os.getenv("DB_USER")}:{os.getenv("DB_PASSWORD")}@{os.getenv("DB_HOST")}:{os.getenv("DB_PORT")}/{os.getenv("DB_NAME")}')

@st.cache_data(ttl=600)
def load_customer_data():
    query = """
    SELECT f.order_datetime, f.line_total, f.invoice_no, c.customer_id, c.customer_segment
    FROM public.fact_sales f
    JOIN public.dim_customer c ON f.customer_key = c.customer_key
    """
    df = pd.read_sql(query, engine)
    df['line_total'] = pd.to_numeric(df['line_total'], errors='coerce')
    df['order_datetime'] = pd.to_datetime(df['order_datetime'])
    return df.dropna()

df = load_customer_data()

st.header("👤 Customer Analysis")

# RFM
today = datetime.now()
rfm = df.groupby('customer_id').agg({
    'order_datetime': lambda x: (today - x.max()).days,
    'invoice_no': 'nunique',
    'line_total': 'sum'
}).rename(columns={'order_datetime': 'recency', 'invoice_no': 'frequency', 'line_total': 'monetary'})

fig_rfm = px.scatter(rfm, x='recency', y='monetary', size='frequency', color='monetary',
                     title="RFM Analysis", labels={'monetary': 'Monetary ($)', 'recency': 'Recency (days)'})
st.plotly_chart(fig_rfm, use_container_width=True)
# ===============================
# COHORT RETENTION
# ===============================
df['cohort_month'] = (
    df.groupby('customer_id')['order_datetime']
    .transform('min')
    .dt.to_period('M')
)

df['order_month'] = df['order_datetime'].dt.to_period('M')

cohort = (
    df.groupby(['cohort_month', 'order_month'])['customer_id']
    .nunique()
    .reset_index()
)

cohort['period'] = (cohort['order_month'] - cohort['cohort_month']).apply(lambda x: x.n)

pivot = cohort.pivot_table(
    index='cohort_month',
    columns='period',
    values='customer_id'
)

# Convert sang % retention
pivot = pivot.divide(pivot.iloc[:, 0], axis=0).round(3) * 100

# ⚠️ QUAN TRỌNG: convert Period → string
pivot.index = pivot.index.astype(str)

fig_cohort = px.imshow(
    pivot,
    title="📦 Customer Cohort Retention (%)",
    labels=dict(x="Months Since First Purchase", y="Cohort Month", color="Retention %"),
    text_auto=".1f",
    color_continuous_scale="Blues"
)

fig_cohort.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",

)

st.plotly_chart(fig_cohort, use_container_width=True)
