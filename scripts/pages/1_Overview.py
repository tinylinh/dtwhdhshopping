import streamlit as st
import pandas as pd
import plotly.express as px
from millify import millify
from streamlit_extras.metric_cards import style_metric_cards
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()

# Kết nối DB (giữ nguyên cách của bạn)
engine = create_engine(
    f'postgresql://{os.getenv("DB_USER")}:{os.getenv("DB_PASSWORD")}@'
    f'{os.getenv("DB_HOST")}:{os.getenv("DB_PORT")}/{os.getenv("DB_NAME")}'
)

st.set_page_config(page_title="Retail Dashboard - Overview", layout="wide")
st.title("📊 Sales Overview")

# Load data với caching
@st.cache_data(ttl=600)
def load_overview_data():
    query = """
    SELECT 
        f.line_total, 
        f.order_datetime, 
        c.country, 
        d.date,
        d.year,   -- Giả sử dim_date có year để tính YoY
        d.month
    FROM public.fact_sales f
    JOIN public.dim_customer c ON f.customer_key = c.customer_key
    JOIN public.dim_date d ON f.date_id = d.date_id
    """
    df = pd.read_sql(query, engine)
    df['line_total'] = pd.to_numeric(df['line_total'], errors='coerce')
    df['date'] = pd.to_datetime(df['date'])
    return df.dropna()

df = load_overview_data()

# Sidebar filters
st.sidebar.header("Bộ Lọc")
date_range = st.sidebar.date_input(
    "Khoảng Thời Gian",
    value=(df['date'].min(), df['date'].max()),
    min_value=df['date'].min(),
    max_value=df['date'].max()
)

selected_countries = st.sidebar.multiselect(
    "Quốc Gia",
    options=sorted(df['country'].unique()),
    default=sorted(df['country'].unique())[:5]
)

# Apply filters
df_filtered = df[
    (df['date'] >= pd.to_datetime(date_range[0])) &
    (df['date'] <= pd.to_datetime(date_range[1])) &
    (df['country'].isin(selected_countries)) if selected_countries else (df['date'] >= pd.to_datetime(date_range[0])) & (df['date'] <= pd.to_datetime(date_range[1]))
]

# Tính KPI
total_revenue = df_filtered['line_total'].sum()
total_transactions = len(df_filtered)
unique_countries = df_filtered['country'].nunique()

# Growth YoY (nếu có nhiều năm)
if 'year' in df_filtered.columns:
    current_year = df_filtered['date'].dt.year.max()
    revenue_current = df_filtered[df_filtered['date'].dt.year == current_year]['line_total'].sum()
    revenue_prev = df_filtered[df_filtered['date'].dt.year == current_year - 1]['line_total'].sum()
    growth_yoy = ((revenue_current - revenue_prev) / revenue_prev * 100) if revenue_prev > 0 else 0
else:
    growth_yoy = 0

# KPI Cards đẹp
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Revenue", f"${millify(total_revenue, precision=2)}", delta=f"{growth_yoy:.1f}% YoY" if growth_yoy != 0 else None)
with col2:
    st.metric("Total Transactions", millify(total_transactions))
with col3:
    st.metric("Unique Countries", unique_countries)
with col4:
    st.metric("Date Range", f"{df_filtered['date'].min().date()} → {df_filtered['date'].max().date()}")

style_metric_cards(background_color="#0F0E0E", border_left_color="#636EFA")

# Revenue Trend (Monthly để mượt hơn với data lớn)
st.markdown("### Revenue Trend Over Time")
df_trend = df_filtered.groupby(pd.Grouper(key='date', freq='M'))['line_total'].sum().reset_index()
fig_line = px.line(df_trend, x='date', y='line_total', title="Doanh Thu Theo Tháng")
fig_line.update_layout(template="plotly_white", hovermode="x unified")
st.plotly_chart(fig_line, use_container_width=True)

# Top Countries & Map
col_left, col_right = st.columns(2)

with col_left:
    st.markdown("### Top 10 Countries by Revenue")
    df_country = df_filtered.groupby('country')['line_total'].sum().sort_values(ascending=False).head(10).reset_index()
    fig_bar = px.bar(df_country, x='line_total', y='country', orientation='h',
                     title="Top 10 Quốc Gia Theo Doanh Thu", color='line_total', color_continuous_scale="Blues")
    fig_bar.update_layout(yaxis={'categoryorder': 'total ascending'})
    st.plotly_chart(fig_bar, use_container_width=True)

with col_right:
    st.markdown("### Revenue Distribution by Country")
    fig_pie = px.pie(df_country, values='line_total', names='country', title="Phân Bổ Doanh Thu Top 10")
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig_pie, use_container_width=True)

# Bonus: World Map (nếu muốn thêm)
st.markdown("### Global Revenue Map")
country_map = df_filtered.groupby('country')['line_total'].sum().reset_index()
fig_map = px.choropleth(country_map, locations='country', locationmode='country names',
                        color='line_total', title="Doanh Thu Theo Quốc Gia (Bản Đồ)",
                        color_continuous_scale="Greens")
st.plotly_chart(fig_map, use_container_width=True)