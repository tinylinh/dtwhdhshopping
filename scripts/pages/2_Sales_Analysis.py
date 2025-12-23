import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
from utils.load_css import load_css 
st.set_page_config(
    page_title="Sales Analysis",
    page_icon="📈",
    layout="wide"
)

load_css()
# ===============================
# PAGE CONFIG
# ===============================
st.set_page_config(
    page_title="Sales Analysis",
    page_icon="📈",
    layout="wide"
)

# ===============================
# GLOBAL CSS: NỀN TRẮNG – CHỮ ĐEN
# ===============================
st.markdown(
    """
    <style>
    .stApp {
        background-color: #FFF;
    }

    html, body, p, span, div, label,
    h1, h2, h3, h4, h5, h6 {
        color: #000 !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ===============================
# DB CONNECTION
# ===============================
load_dotenv()
engine = create_engine(
    f'postgresql://{os.getenv("DB_USER")}:{os.getenv("DB_PASSWORD")}'
    f'@{os.getenv("DB_HOST")}:{os.getenv("DB_PORT")}/{os.getenv("DB_NAME")}'
)

# ===============================
# LOAD DATA
# ===============================
@st.cache_data(ttl=600)
def load_sales_data():
    query = """
    SELECT
        f.line_total,
        f.quantity,
        f.unit_price,
        f.order_datetime,
        d.year,
        d.month,
        d.day_of_week,
        d.quarter
    FROM public.fact_sales f
    JOIN public.dim_date d ON f.date_id = d.date_id
    """
    df = pd.read_sql(query, engine)
    df['line_total'] = pd.to_numeric(df['line_total'], errors='coerce')
    df['order_datetime'] = pd.to_datetime(df['order_datetime'])
    df['hour'] = df['order_datetime'].dt.hour
    return df.dropna()

df = load_sales_data()

# ===============================
# PAGE TITLE
# ===============================
st.header("📈 Sales Analysis")

# ===============================
# COMMON CHART LAYOUT (WHITE THEME)
# ===============================
def apply_white_theme(fig, y_title="Revenue"):
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(color="black", size=13),
        title=dict(font=dict(size=18, color="black")),
        xaxis=dict(
            showgrid=True,
            gridcolor="#121313",
            zeroline=False
        ),
        yaxis=dict(
            title=y_title,
            showgrid=True,
            gridcolor="#070707",
            zeroline=False
        ),
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

# ===============================
# MONTHLY REVENUE
# ===============================
df_month = (
    df.groupby(['year', 'month'], as_index=False)['line_total']
    .sum()
)
df_month['date'] = pd.to_datetime(
    df_month[['year', 'month']].assign(day=1)
)

fig_month = px.bar(
    df_month,
    x='date',
    y='line_total',
    title="📅 Monthly Revenue Trend",
    labels={"line_total": "Revenue", "date": "Month"}
)
fig_month = apply_white_theme(fig_month)

st.plotly_chart(fig_month, use_container_width=True)

# ===============================
# DAY OF WEEK & HOUR ANALYSIS
# ===============================
col1, col2 = st.columns(2)

with col1:
    df_dow = df.groupby('day_of_week', as_index=False)['line_total'].sum()
    fig_dow = px.bar(
        df_dow,
        x='day_of_week',
        y='line_total',
        title="📊 Revenue by Day of Week",
        labels={"day_of_week": "Day of Week", "line_total": "Revenue"}
    )
    fig_dow = apply_white_theme(fig_dow)
    st.plotly_chart(fig_dow, use_container_width=True)

with col2:
    df_hour = df.groupby('hour', as_index=False)['line_total'].sum()
    fig_hour = px.line(
        df_hour,
        x='hour',
        y='line_total',
        markers=True,
        title="⏰ Revenue by Hour",
        labels={"hour": "Hour of Day", "line_total": "Revenue"}
    )
    fig_hour = apply_white_theme(fig_hour)
    st.plotly_chart(fig_hour, use_container_width=True)
