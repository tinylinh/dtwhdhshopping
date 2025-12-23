import streamlit as st

# Dòng này BẮT BUỘC để multi-page hoạt động và sidebar hiện rõ
st.set_page_config(
    page_title="Retail Analytics Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"  # Buộc sidebar luôn mở
)

st.title("🛒 Online Retail Analytics Dashboard")
st.markdown("""
**Professional Multi-Page Dashboard**  
Phân tích doanh thu, khách hàng, sản phẩm và địa lý  
Dataset: Online Retail II | Built with dbt + Streamlit
""")

st.markdown("### 👈 Menu điều hướng nằm bên trái")
st.info("Nếu không thấy menu, hãy kiểm tra lại thư mục `pages/` có nằm đúng vị trí không.")