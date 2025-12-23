import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()
engine = create_engine(f'postgresql://{os.getenv("DB_USER")}:{os.getenv("DB_PASSWORD")}@{os.getenv("DB_HOST")}:{os.getenv("DB_PORT")}/{os.getenv("DB_NAME")}')

@st.cache_data(ttl=600)
def load_sales_data():
    query = """
    SELECT f.line_total, f.quantity, f.unit_price, f.order_datetime, d.year, d.month, d.day_of_week, d.quarter
    FROM public.fact_sales f
    JOIN public.dim_date d ON f.date_id = d.date_id
    """
    df = pd.read_sql(query, engine)
    df['line_total'] = pd.to_numeric(df['line_total'], errors='coerce')
    df['hour'] = pd.to_datetime(df['order_datetime']).dt.hour
    return df.dropna()

df = load_sales_data()

st.header("📈 Sales Analysis")

# Monthly
df_month = df.groupby(['year', 'month'])['line_total'].sum().reset_index()
df_month['date'] = pd.to_datetime(df_month[['year', 'month']].assign(day=1))
fig_month = px.bar(df_month, x='date', y='line_total', title="Monthly Revenue")
st.plotly_chart(fig_month, use_container_width=True)

# Day of week + Hour
col1, col2 = st.columns(2)
with col1:
    df_dow = df.groupby('day_of_week')['line_total'].sum().reset_index()
    fig_dow = px.bar(df_dow, x='day_of_week', y='line_total', title="Revenue by Day of Week")
    st.plotly_chart(fig_dow, use_container_width=True)

with col2:
    df_hour = df.groupby('hour')['line_total'].sum().reset_index()
    fig_hour = px.line(df_hour, x='hour', y='line_total', title="Revenue by Hour")
    st.plotly_chart(fig_hour, use_container_width=True)