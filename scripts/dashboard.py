import streamlit as st
import os
from utils.load_css import load_css

st.set_page_config(
    page_title="Retail Analytics Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_css() 

# Ép nền trắng toàn dashboard
st.markdown(
    """
    <style>
    /* Nền trắng */
    .stApp {
        background-color: #000;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #000;
    }

    /* ÉP TOÀN BỘ CHỮ THÀNH MÀU ĐEN */
    html, body, p, span, div, label, h1, h2, h3, h4, h5, h6 {
        color: #FFF !important;
    }

    /* Chữ trong metric */
    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricDelta"] {
        color: #000000 !important;
    }

    /* Card KPI */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.06);
    }
    </style>
    """,
    unsafe_allow_html=True
)


st.title("🛒 Online Retail Analytics Dashboard")
st.markdown("""
**Professional Multi-Page Dashboard**  
Phân tích doanh thu, khách hàng, sản phẩm và địa lý  
Dataset: Online Retail II | Built with dbt + Streamlit
""")

st.markdown("### 👈 Menu điều hướng nằm bên trái")

