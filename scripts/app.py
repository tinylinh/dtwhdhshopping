import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()

# Kết nối PostgreSQL (dùng .env của bạn)
engine = create_engine(
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@"
    f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

st.set_page_config(page_title="Retail Sales Dashboard", layout="wide")
st.title("🏪 Retail Sales Overview Dashboard")
st.markdown("**Data Warehouse built with Python + dbt + PostgreSQL**")

# --------------------- 1. KPI Area ---------------------
@st.cache_data(ttl=3600)
def get_kpi():
    query = """
    SELECT 
      SUM(line_total) AS total_revenue,
      COUNT(*) AS total_transactions,
      COUNT(DISTINCT invoice_no) AS unique_orders,
      COUNT(DISTINCT customer_key) AS unique_customers
    FROM fact_sales
    """
    return pd.read_sql(query, engine).iloc[0]

kpi = get_kpi()

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(label="Total Revenue (£)", value=f"£{kpi.total_revenue:,.0f}")
with col2:
    st.metric(label="Total Transactions", value=f"{kpi.total_transactions:,}")
with col3:
    st.metric(label="Unique Orders", value=f"{kpi.unique_orders:,}")
with col4:
    st.metric(label="Unique Customers", value=f"{kpi.unique_customers:,}")

st.markdown("---")

# --------------------- 2. Time Area ---------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("Revenue Trend by Month")
    query_month = """
    SELECT dd.year_month, SUM(fs.line_total) AS revenue
    FROM fact_sales fs
    JOIN dim_date dd ON fs.date_id = dd.date_id
    GROUP BY dd.year_month
    ORDER BY dd.year_month
    """
    df_month = pd.read_sql(query_month, engine)
    fig_month = px.line(df_month, x="year_month", y="revenue", markers=True)
    fig_month.update_layout(xaxis_title="", yaxis_title="Revenue (£)")
    st.plotly_chart(fig_month, use_container_width=True)

with col2:
    st.subheader("Revenue by Day of Week")
    query_day = """
    SELECT dd.day_name, SUM(fs.line_total) AS revenue
    FROM fact_sales fs
    JOIN dim_date dd ON fs.date_id = dd.date_id
    GROUP BY dd.day_name, dd.day_of_week_iso
    ORDER BY dd.day_of_week_iso
    """
    df_day = pd.read_sql(query_day, engine)
    fig_day = px.bar(df_day, x="day_name", y="revenue", color="day_name")
    fig_day.update_layout(showlegend=False, xaxis_title="", yaxis_title="Revenue (£)")
    st.plotly_chart(fig_day, use_container_width=True)

st.markdown("---")

# --------------------- 3. Customer Area ---------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("Revenue by Country (Map)")
    query_country = """
    SELECT dc.country, SUM(fs.line_total) AS revenue
    FROM fact_sales fs
    JOIN dim_customer dc ON fs.customer_key = dc.customer_key
    GROUP BY dc.country
    ORDER BY revenue DESC
    """
    df_country = pd.read_sql(query_country, engine)
    fig_map = px.choropleth(df_country, locations="country", locationmode="country names",
                            color="revenue", hover_name="country",
                            color_continuous_scale="Greens", title="Revenue by Country")
    st.plotly_chart(fig_map, use_container_width=True)

with col2:
    st.subheader("Customer Segments")
    query_seg = """
    SELECT customer_segment, COUNT(*) AS customer_count, SUM(fs.line_total) AS revenue
    FROM dim_customer dc
    LEFT JOIN fact_sales fs ON dc.customer_key = fs.customer_key
    GROUP BY customer_segment
    ORDER BY revenue DESC
    """
    df_seg = pd.read_sql(query_seg, engine)
    fig_seg = px.pie(df_seg, values="revenue", names="customer_segment", hole=0.4)
    st.plotly_chart(fig_seg, use_container_width=True)

st.markdown("---")

# --------------------- 4. Product Area ---------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("Top 10 Products by Revenue")
    query_top10 = """
    SELECT dp.description, SUM(fs.line_total) AS revenue
    FROM fact_sales fs
    JOIN dim_product dp ON fs.product_key = dp.product_key
    GROUP BY dp.description
    ORDER BY revenue DESC
    LIMIT 10
    """
    df_top10 = pd.read_sql(query_top10, engine)
    fig_top10 = px.bar(df_top10, x="revenue", y="description", orientation="h")
    fig_top10.update_layout(yaxis={'categoryorder':'total ascending'}, xaxis_title="Revenue (£)", yaxis_title="")
    st.plotly_chart(fig_top10, use_container_width=True)

with col2:
    st.subheader("Revenue by Category")
    query_cat = """
    SELECT dp.category, SUM(fs.line_total) AS revenue
    FROM fact_sales fs
    JOIN dim_product dp ON fs.product_key = dp.product_key
    GROUP BY dp.category
    ORDER BY revenue DESC
    """
    df_cat = pd.read_sql(query_cat, engine)
    fig_cat = px.bar(df_cat, x="category", y="revenue", color="category")
    fig_cat.update_layout(showlegend=False, xaxis_title="", yaxis_title="Revenue (£)")
    st.plotly_chart(fig_cat, use_container_width=True)

st.markdown("---")

# --------------------- 5. Behavior Area ---------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("Purchase Classification (Single / Multi / Bulk)")
    query_tier = """
    SELECT quantity_tier, COUNT(*) AS transactions
    FROM fact_sales
    GROUP BY quantity_tier
    """
    df_tier = pd.read_sql(query_tier, engine)
    fig_tier = px.pie(df_tier, values="transactions", names="quantity_tier", hole=0.5)
    st.plotly_chart(fig_tier, use_container_width=True)

with col2:
    st.subheader("Peak Order Hour")
    query_hour = """
    SELECT order_hour, COUNT(*) AS transactions
    FROM fact_sales
    GROUP BY order_hour
    ORDER BY order_hour
    """
    df_hour = pd.read_sql(query_hour, engine)
    fig_hour = px.line(df_hour, x="order_hour", y="transactions", markers=True)
    fig_hour.update_layout(xaxis_title="Hour of Day", yaxis_title="Number of Transactions")
    st.plotly_chart(fig_hour, use_container_width=True)

st.success("Dashboard hoàn tất – Dữ liệu từ Star Schema (dbt models)!")