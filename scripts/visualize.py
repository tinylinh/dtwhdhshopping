import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
from datetime import datetime, timedelta
import numpy as np

# Load environment variables from .env
load_dotenv()

# Database connection (using your .env)
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

engine = create_engine(f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}')

# Cache data loading
@st.cache_data(ttl=300)  # Cache 5 mins
def load_data(query):
    return pd.read_sql_query(query, engine)

# Sidebar filters
st.sidebar.title("🔍 Filters")

# Lấy danh sách countries và categories
countries = load_data("SELECT DISTINCT country FROM public.dim_customer ORDER BY country")
categories = load_data("SELECT DISTINCT category FROM public.dim_product ORDER BY category")

# DEFAULT: Bao gồm United Kingdom và một số countries phổ biến
default_countries = ['United Kingdom'] + [c for c in countries['country'].tolist() if c != 'United Kingdom'][:5]
selected_countries = st.sidebar.multiselect(
    "Countries", 
    options=countries['country'].tolist(), 
    default=default_countries  # UK luôn được chọn mặc định
)

# DEFAULT: Tất cả categories
selected_categories = st.sidebar.multiselect(
    "Product Categories", 
    options=categories['category'].tolist(), 
    default=categories['category'].tolist()  # Chọn tất cả mặc định → an toàn nhất
)

# Date range: Default toàn bộ dữ liệu (2009-2011)
min_date = datetime(2009, 12, 1).date()
max_date = datetime(2011, 12, 9).date()
date_range = st.sidebar.date_input(
    "Date Range", 
    [min_date, max_date],  # Default full range
    min_value=min_date,
    max_value=max_date
)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = min_date
    end_date = max_date

# Base query with filters
base_query = f"""
SELECT 
    f.sales_key, f.invoice_no, f.quantity, f.unit_price, f.line_total, f.order_datetime,
    c.customer_id, c.country, c.total_revenue, c.customer_segment,
    p.stock_code, p.category,
    d.date, d.year, d.month, d.day, d.quarter, d.week_of_year, d.day_of_week
FROM public.fact_sales f
JOIN public.dim_customer c ON f.customer_key = c.customer_key
JOIN public.dim_product p ON f.product_key = p.product_key
JOIN public.dim_date d ON f.date_id = d.date_id
WHERE d.date BETWEEN '{start_date}' AND '{end_date}'
AND c.country IN ({','.join([f"'{c}'" for c in selected_countries])})
AND p.category IN ({','.join([f"'{cat}'" for cat in selected_categories])})
"""

@st.cache_data(ttl=300)
def get_filtered_data():
    df_raw = load_data(base_query)
    # FIX DTYPE ERROR: Convert string/object to numeric
    df_raw['line_total'] = pd.to_numeric(df_raw['line_total'], errors='coerce')
    df_raw['quantity'] = pd.to_numeric(df_raw['quantity'], errors='coerce')
    df_raw['unit_price'] = pd.to_numeric(df_raw['unit_price'], errors='coerce')
    df_raw['total_revenue'] = pd.to_numeric(df_raw['total_revenue'], errors='coerce')
    # Drop invalid rows
    df_clean = df_raw.dropna(subset=['line_total', 'quantity', 'unit_price'])
    return df_clean

df = get_filtered_data()

if df.empty:
    st.warning("⚠️ No data matches current filters. Please adjust: try including 'United Kingdom' and full date range 2009-2011.")
    st.stop()

# KPI Metrics
total_revenue = df['line_total'].sum()
total_orders = df['invoice_no'].nunique()
total_customers = df['customer_id'].nunique()
avg_order_value = total_revenue / total_orders if total_orders > 0 else 0

# Dashboard Title
st.title("🛒 Online Retail Analytics Dashboard")
st.markdown("**Professional BI Dashboard** – Sales Trends, Customer Behavior, Product Performance | Powered by dbt + Streamlit + Plotly")

# KPI Cards
col1, col2, col3, col4 = st.columns(4)
col1.metric("💰 Total Revenue", f"${total_revenue:,.2f}")
col2.metric("📦 Total Orders", f"{total_orders:,}")
col3.metric("👥 Unique Customers", f"{total_customers:,}")
col4.metric("💵 Avg Order Value", f"${avg_order_value:,.2f}")

# Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Overview", "📈 Sales", "👤 Customers", "📱 Products", "🔬 Advanced"])

with tab1:
    st.header("📊 Overview")
    # Sales Trend
    df_time = df.groupby('date')['line_total'].sum().reset_index()
    fig_time = px.line(df_time, x='date', y='line_total', title='Revenue Trend Over Time')
    fig_time.update_traces(line_color='#1f77b4')
    fig_time.update_layout(hovermode='x unified', height=400)
    st.plotly_chart(fig_time, use_container_width=True)

    df_country = df.groupby('country')['line_total'].sum().reset_index()

    if len(df_country) == 1:
        # Nếu chỉ 1 quốc gia: Tạo dummy data để có gradient (một quốc gia màu tối, thế giới còn lại màu nhạt)
        world_countries = px.data.gapminder()['country'].unique()  # List tất cả countries
        world_df = pd.DataFrame({'country': world_countries})
        world_df = world_df.merge(df_country, on='country', how='left').fillna(0)
        map_data = world_df
        title_map = f'Revenue by Country (Zoomed to {df_country["country"].iloc[0]})'
        color_scale = 'Viridis'
    else:
        map_data = df_country
        title_map = 'Revenue by Country'
        color_scale = 'Viridis'

    fig_map = px.choropleth(
        map_data, 
        locations='country', 
        locationmode='country names', 
        color='line_total', 
        title=title_map,
        color_continuous_scale=color_scale,
        labels={'line_total': 'Revenue ($)'}
    )

    # Auto zoom vào các quốc gia có dữ liệu
    fig_map.update_geos(fitbounds="locations", visible=False)  # Ẩn base map thừa, zoom tự động

    # Nếu chỉ 1 quốc gia: Thêm annotation lớn ở giữa
    if len(df_country) == 1:
        country_name = df_country['country'].iloc[0]
        revenue = df_country['line_total'].iloc[0]
        fig_map.add_annotation(
            text=f"{country_name}<br>Total Revenue: ${revenue:,.0f}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font_size=20, font_color="white", bgcolor="rgba(0,0,0,0.6)"
        )

    st.plotly_chart(fig_map, use_container_width=True)
    # Monthly Sales
    df_month = df.groupby(['year', 'month'])['line_total'].sum().reset_index()
    df_month['month_name'] = pd.to_datetime(df_month[['year', 'month']].assign(day=1)).dt.strftime('%b %Y')
    fig_month = px.bar(df_month, x='month_name', y='line_total', title='Monthly Revenue')
    st.plotly_chart(fig_month, use_container_width=True)

    # Day of Week
    df_dow = df.groupby('day_of_week')['line_total'].sum().reset_index()
    fig_dow = px.bar(df_dow, x='day_of_week', y='line_total', title='Sales by Day of Week')
    st.plotly_chart(fig_dow, use_container_width=True)

with tab3:
    st.header("👤 Customer Analysis")
    # Segments Pie
    df_segment = df.groupby('customer_segment')['customer_id'].nunique().reset_index(name='count')
    fig_segment = px.pie(df_segment, values='count', names='customer_segment', title='Customer Segments Distribution')
    st.plotly_chart(fig_segment, use_container_width=True)

    # Top Customers
    df_top_cust = df.groupby('customer_id')['line_total'].sum().nlargest(10).reset_index()
    fig_top_cust = px.bar(df_top_cust, x='customer_id', y='line_total', title='Top 10 Customers by Revenue')
    st.plotly_chart(fig_top_cust, use_container_width=True)

with tab4:
    st.header("📱 Product Analysis")
    # Top Products
    df_top_prod = df.groupby('stock_code')['line_total'].sum().nlargest(10).reset_index()
    fig_top_prod = px.bar(df_top_prod, x='stock_code', y='line_total', title='Top 10 Products by Revenue')
    st.plotly_chart(fig_top_prod, use_container_width=True)

    # Category Performance
    df_cat = df.groupby('category')['line_total'].sum().reset_index().sort_values('line_total', ascending=False)
    fig_cat = px.bar(df_cat, x='category', y='line_total', title='Revenue by Product Category')
    fig_cat.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_cat, use_container_width=True)

with tab5:
    st.header("🔬 Advanced Analytics")
    # RFM (Simplified)
    rfm_df = df.groupby('customer_id').agg({
        'line_total': 'sum',
        'invoice_no': 'nunique'
    }).rename(columns={'line_total': 'monetary', 'invoice_no': 'frequency'})
    fig_rfm = px.scatter(rfm_df, x='frequency', y='monetary', 
                         title='RFM Analysis (Frequency vs Monetary)', size_max=15)
    st.plotly_chart(fig_rfm, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("*Dashboard built with ❤️ using dbt Data Warehouse | Dataset: Online Retail II UCI*")