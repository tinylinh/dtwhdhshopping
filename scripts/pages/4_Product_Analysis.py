import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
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
def load_product_data():
    query = """
    SELECT 
        f.line_total, f.quantity, f.unit_price,
        p.stock_code, p.category
    FROM public.fact_sales f
    JOIN public.dim_product p ON f.product_key = p.product_key
    """
    df = pd.read_sql(query, engine)
    df['line_total'] = pd.to_numeric(df['line_total'], errors='coerce')
    df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')
    df['unit_price'] = pd.to_numeric(df['unit_price'], errors='coerce')
    return df.dropna()

df = load_product_data()

st.header("📦 Product Analysis")

# Top 20 Products by Revenue
top_n = st.slider("Number of Top Products", 5, 30, 15)
df_top_prod = df.groupby('stock_code')['line_total'].sum().nlargest(top_n).reset_index()
fig_top_prod = px.bar(
    df_top_prod, 
    x='stock_code', 
    y='line_total', 
    title=f"Top {top_n} Products by Revenue",
    labels={'line_total': 'Revenue ($)', 'stock_code': 'Stock Code'},
    color='line_total',
    color_continuous_scale='Oranges'
)
fig_top_prod.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig_top_prod, use_container_width=True)

# Revenue by Category
df_cat = df.groupby('category')['line_total'].sum().sort_values(ascending=False).reset_index()
fig_cat = px.bar(
    df_cat, 
    x='category', 
    y='line_total', 
    title="Revenue by Product Category",
    color='line_total',
    color_continuous_scale='Blues'
)
fig_cat.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig_cat, use_container_width=True)

# Price vs Quantity Scatter (Product Performance)
df_scatter = df.groupby('stock_code').agg({
    'line_total': 'sum',
    'quantity': 'sum',
    'unit_price': 'mean'
}).reset_index()

fig_scatter = px.scatter(
    df_scatter,
    x='quantity',
    y='unit_price',
    size='line_total',
    color='line_total',
    hover_name='stock_code',
    title="Product Performance: Quantity vs Unit Price (Size = Revenue)",
    labels={'quantity': 'Total Quantity Sold', 'unit_price': 'Average Unit Price ($)'},
    log_x=True,
    color_continuous_scale='Viridis'
)
st.plotly_chart(fig_scatter, use_container_width=True)

# Top Categories Pie
df_cat_pie = df.groupby('category')['line_total'].sum().reset_index()
fig_pie = px.pie(df_cat_pie, values='line_total', names='category', title="Revenue Share by Category")
st.plotly_chart(fig_pie, use_container_width=True)