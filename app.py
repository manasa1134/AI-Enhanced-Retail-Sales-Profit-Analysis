from pathlib import Path
import os

import streamlit as st
import streamlit.components.v1 as components

from src.analysis import build_insights, filter_data, load_data
from src.ai_insights import generate_ai_business_insights
from src.forecast import forecast_next_months
from src import dashboard_ui as ui


st.set_page_config(
    page_title="AI-Enhanced Retail Sales & Profit Analysis",
    page_icon="📊",
    layout="wide",
)

st.markdown(ui.APP_CSS, unsafe_allow_html=True)

df = load_data(Path(__file__).parent / "data" / "retail_sales.xlsx")

with st.sidebar:
    st.header("Filters")
    regions = st.multiselect(
        "Region",
        sorted(df["Region"].dropna().unique()),
        default=sorted(df["Region"].dropna().unique()),
    )
    categories = st.multiselect(
        "Product Category",
        sorted(df["Product Category"].dropna().unique()),
        default=sorted(df["Product Category"].dropna().unique()),
    )
    start, end = st.date_input(
        "Order date range",
        value=(df["Order Date"].min().date(), df["Order Date"].max().date()),
    )

data = filter_data(df, regions, categories, start, end)
if data.empty:
    st.warning("No records match the selected filters.")
    st.stop()

st.markdown(
    ui.hero_html(
        "AI-Enhanced Retail Sales & Profit Analysis",
        "Interactive retail analytics with calculated business insights, sales forecasting "
        "and optional Gemini-powered recommendations.",
        [
            format(len(data), ",") + " records",
            str(start) + " to " + str(end),
            str(len(regions)) + " regions",
            str(len(categories)) + " categories",
        ],
    ),
    unsafe_allow_html=True,
)

# KPI cards (HTML/CSS)
st.markdown(ui.kpi_cards_html(data), unsafe_allow_html=True)

tab_charts, tab_insights, tab_ai, tab_data = st.tabs(
    ["Dashboard", "Insights & Forecast", "AI Analyst", "Data"]
)

# ---- Dashboard: interactive charts (self-contained HTML/CSS/JavaScript) ----
with tab_charts:
    st.markdown(
        ui.section_header_html("Sales & Profit Overview", "Interactive charts for the selected filters"),
        unsafe_allow_html=True,
    )
    components.html(ui.charts_html(data), height=ui.CHARTS_HEIGHT, scrolling=True)

# ---- Insights & Forecast ----
with tab_insights:
    st.markdown(
        ui.section_header_html(
            "Calculated Business Insights", "Calculated directly from the filtered dataset"
        ),
        unsafe_allow_html=True,
    )
    st.markdown(ui.insights_html(build_insights(data)), unsafe_allow_html=True)

    st.markdown(
        ui.section_header_html(
            "Three-Month Sales Forecast",
            "Random Forest baseline. Forecast values are educational estimates, not guaranteed predictions.",
        ),
        unsafe_allow_html=True,
    )
    if st.button("Generate forecast"):
        try:
            forecast, scores = forecast_next_months(df, 3)
            st.markdown(ui.forecast_cards_html(forecast, scores), unsafe_allow_html=True)
            with st.expander("View forecast table"):
                st.dataframe(forecast, use_container_width=True, hide_index=True)
        except ValueError as exc:
            st.warning(str(exc))

# ---- AI Analyst (Gemini) ----
with tab_ai:
    st.markdown(
        ui.section_header_html(
            "AI Business Insights",
            "Key findings, risks to check, recommended actions and follow-up questions for the selected data. "
            "Only aggregated metrics are sent to Gemini; individual customer and order rows are not sent.",
        ),
        unsafe_allow_html=True,
    )
    if st.button("Generate AI Business Insights", type="primary"):
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
            try:
                api_key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
            except Exception:
                api_key = ""

        if not api_key:
            st.info(
                "Gemini is not configured yet. Add GEMINI_API_KEY in "
                "Streamlit Cloud → App settings → Secrets."
            )
        else:
            with st.spinner("Gemini is analysing the selected retail metrics..."):
                try:
                    report = generate_ai_business_insights(data, api_key)
                    st.markdown(report)
                except Exception as exc:
                    st.error(
                        "AI insight generation failed. Check the Gemini API key, "
                        "model access, and network connection. Details: " + str(exc)
                    )

# ---- Data ----
with tab_data:
    st.markdown(
        ui.section_header_html("Filtered Data", format(len(data), ",") + " rows match the current filters"),
        unsafe_allow_html=True,
    )
    st.download_button(
        "Download filtered data (CSV)",
        data.to_csv(index=False).encode("utf-8"),
        file_name="filtered_retail_sales.csv",
        mime="text/csv",
    )
    st.dataframe(data, use_container_width=True, hide_index=True)

st.markdown(
    ui.footer_html("AI-Enhanced Retail Sales & Profit Analysis  |  Built with Streamlit, scikit-learn and Gemini"),
    unsafe_allow_html=True,
)
