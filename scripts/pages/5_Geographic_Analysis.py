import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.data as pd_data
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
def load_geo_data():
    query = """
    SELECT c.country, f.line_total
    FROM public.fact_sales f
    JOIN public.dim_customer c ON f.customer_key = c.customer_key
    """
    df = pd.read_sql(query, engine)
    df['line_total'] = pd.to_numeric(df['line_total'], errors='coerce')
    return df.dropna()

df = load_geo_data()

st.header("🌍 Geographic Analysis")

# Summary by Country
df_country = df.groupby('country')['line_total'].sum().reset_index().sort_values('line_total', ascending=False)

col1, col2 = st.columns(2)
with col1:
    st.subheader("Top Countries Table")
    st.dataframe(df_country.head(15).style.format({"line_total": "${:,.0f}"}))

with col2:
    st.subheader("Revenue Share Pie")
    fig_pie = px.pie(df_country.head(10), values='line_total', names='country', title="Top 10 Countries Share")
    st.plotly_chart(fig_pie, use_container_width=True)

# Advanced Choropleth Map with Auto Zoom & Single Country Handling
st.subheader("Interactive World Map - Revenue by Country")

if len(df_country) == 0:
    st.info("No data available.")
else:
    if len(df_country) == 1:
        # Single country: Add dummy world data for gradient + big annotation
        world_countries = pd_data.gapminder()['country'].unique()
        world_df = pd.DataFrame({'country': world_countries})
        world_df = world_df.merge(df_country, on='country', how='left').fillna(0)
        map_data = world_df
        title = f"Revenue Focused on {df_country['country'].iloc[0]}"
    else:
        map_data = df_country
        title = "Global Revenue by Country"

    fig_map = px.choropleth(
        map_data,
        locations="country",
        locationmode="country names",
        color="line_total",
        title=title,
        color_continuous_scale="Viridis",
        labels={'line_total': 'Revenue ($)'},
        hover_data={'line_total': ':$,.0f'}
    )

    # Auto zoom to countries with data
    fig_map.update_geos(fitbounds="locations", visible=False)

    # Special annotation for single country
    if len(df_country) == 1:
        country = df_country['country'].iloc[0]
        revenue = df_country['line_total'].iloc[0]
        fig_map.add_annotation(
            text=f"<b>{country}</b><br>Total Revenue: ${revenue:,.0f}",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font_size=24,
            font_color="white",
            bgcolor="rgba(0,0,0,0.7)",
            bordercolor="white",
            borderwidth=2
        )

    st.plotly_chart(fig_map, use_container_width=True)

# Country Comparison Bar
st.subheader("Country Revenue Comparison")
fig_bar = px.bar(df_country.head(20), x='country', y='line_total', title="Top 20 Countries by Revenue")
fig_bar.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig_bar, use_container_width=True)