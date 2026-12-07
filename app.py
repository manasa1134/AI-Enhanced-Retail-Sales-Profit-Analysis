from pathlib import Path
import os
import streamlit as st
import plotly.express as px
from src.analysis import load_data, build_insights, filter_data
from src.forecast import forecast_next_months
from src.ai_insights import generate_ai_business_insights

st.set_page_config(page_title="Retail Sales & Profit Analysis", page_icon="📊", layout="wide")
st.title("AI-Enhanced Retail Sales & Profit Analysis")
st.caption("Interactive retail analytics with an optional Gemini-powered business analyst.")
df = load_data(Path(__file__).parent / "data" / "retail_sales.xlsx")

with st.sidebar:
    st.header("Filters")
    regions = st.multiselect("Region", sorted(df["Region"].dropna().unique()), default=sorted(df["Region"].dropna().unique()))
    categories = st.multiselect("Product Category", sorted(df["Product Category"].dropna().unique()), default=sorted(df["Product Category"].dropna().unique()))
    start, end = st.date_input("Order date range", value=(df["Order Date"].min().date(), df["Order Date"].max().date()))

data = filter_data(df, regions, categories, start, end)
if data.empty:
    st.warning("No records match the selected filters.")
    st.stop()

kpis = [
    ("Total Sales", format(data["Sales"].sum(), ",.0f")),
    ("Total Profit", format(data["Profit"].sum(), ",.0f")),
    ("Total Orders", format(data["Order ID"].nunique(), ",")),
    ("Average Discount", format(data["Discount"].mean(), ".1%")),
    ("Shipping Cost", format(data["Shipping Cost"].sum(), ",.0f")),
]
for col, (label, value) in zip(st.columns(5), kpis):
    col.metric(label, value)

left, right = st.columns(2)
with left:
    chart = data.groupby("Region", as_index=False)["Sales"].sum()
    st.plotly_chart(px.bar(chart, x="Region", y="Sales", title="Sales by Region"), use_container_width=True)
with right:
    chart = data.groupby("Product Category", as_index=False)["Sales"].sum()
    st.plotly_chart(px.bar(chart, x="Product Category", y="Sales", title="Sales by Product Category"), use_container_width=True)

left, right = st.columns(2)
with left:
    top = data.groupby("Product Name", as_index=False)["Sales"].sum().nlargest(10, "Sales")
    st.plotly_chart(px.bar(top, x="Sales", y="Product Name", orientation="h", title="Top 10 Products by Sales"), use_container_width=True)
with right:
    segment = data.groupby("Customer Segment", as_index=False)["Profit"].sum()
    st.plotly_chart(px.bar(segment, x="Customer Segment", y="Profit", title="Profit by Customer Segment"), use_container_width=True)

monthly = data.assign(Month=data["Order Date"].dt.to_period("M").dt.to_timestamp()).groupby("Month", as_index=False)["Sales"].sum()
st.plotly_chart(px.line(monthly, x="Month", y="Sales", markers=True, title="Monthly Sales Trend"), use_container_width=True)

st.subheader("Calculated business insights")
for insight in build_insights(data):
    st.write("• " + insight)
st.caption("These baseline insights are calculated directly from the filtered dataset.")

st.subheader("AI Business Analyst")
st.write("Ask Gemini to explain the selected data, identify risks and suggest practical actions. Only aggregated figures are sent; individual customer/order rows are not sent.")
if st.button("Generate AI insights", type="primary"):
    api_key = os.getenv("GEMINI_API_KEY", "")
    try:
        api_key = api_key or st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        pass
    if not api_key:
        st.info("To enable this feature, add GEMINI_API_KEY to your environment or Streamlit secrets. See the README setup steps.")
    else:
        with st.spinner("Gemini is analysing the selected business metrics..."):
            try:
                report = generate_ai_business_insights(data, api_key)
                st.markdown(report)
            except Exception as exc:
                st.error("AI request failed. Check your Gemini API key and connection. Details: " + str(exc))

st.subheader("Three-month sales forecast")
st.write("Random Forest baseline. Forecast values are educational estimates, not guaranteed predictions.")
if st.button("Generate forecast"):
    try:
        forecast, scores = forecast_next_months(df, 3)
        st.write("MAE: " + format(scores["mae"], ",.0f") + " | RMSE: " + format(scores["rmse"], ",.0f") + " | R2: " + format(scores["r2"], ".3f"))
        st.dataframe(forecast, use_container_width=True, hide_index=True)
    except ValueError as exc:
        st.warning(str(exc))

with st.expander("View filtered Excel data"):
    st.dataframe(data, use_container_width=True, hide_index=True)
