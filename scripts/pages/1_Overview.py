import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()
engine = create_engine(f'postgresql://{os.getenv("DB_USER")}:{os.getenv("DB_PASSWORD")}@{os.getenv("DB_HOST")}:{os.getenv("DB_PORT")}/{os.getenv("DB_NAME")}')

@st.cache_data(ttl=600)
def load_overview_data():
    query = """
    SELECT f.line_total, f.order_datetime, c.country, d.date
    FROM public.fact_sales f
    JOIN public.dim_customer c ON f.customer_key = c.customer_key
    JOIN public.dim_date d ON f.date_id = d.date_id
    """
    df = pd.read_sql(query, engine)
    df['line_total'] = pd.to_numeric(df['line_total'], errors='coerce')
    return df.dropna()

df = load_overview_data()

st.header("📊 Overview")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"${df['line_total'].sum():,.0f}")
col2.metric("Total Transactions", f"{len(df):,}")
col3.metric("Countries", df['country'].nunique())
col4.metric("Date Range", f"{df['date'].min()} → {df['date'].max()}")

# Trend
df_trend = df.groupby('date')['line_total'].sum().reset_index()
fig = px.line(df_trend, x='date', y='line_total', title="Revenue Trend")
st.plotly_chart(fig, use_container_width=True)

# Country contribution
df_country = df.groupby('country')['line_total'].sum().sort_values(ascending=False).head(10).reset_index()
fig_pie = px.pie(df_country, values='line_total', names='country', title="Top 10 Countries by Revenue")
st.plotly_chart(fig_pie, use_container_width=True)