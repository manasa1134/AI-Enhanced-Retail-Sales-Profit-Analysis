import streamlit as st
import pandas as pd
from src.analysis import generate_business_insights
from src.forecast import train_and_evaluate

st.set_page_config(page_title="AI-Enhanced Retail Analytics", page_icon="📊", layout="wide")
st.title("AI-Enhanced Retail Sales & Profit Analysis")
st.caption("Retail business analysis with explainable insights and a machine-learning sales forecast")

uploaded = st.file_uploader("Upload the retail sales dataset (CSV)", type=["csv"])
if uploaded is None:
    st.info("Please upload your retail sales CSV file to view the dashboard.")
    st.stop()

try:
    df = pd.read_csv(uploaded, parse_dates=["Order Date", "Ship Date"])
except Exception as exc:
    st.error(f"Could not read the dataset: {exc}")
    st.stop()

required = [
    "Order Date", "Sales", "Profit", "Discount", "Order ID",
    "Region", "Product Category", "Product Name", "Customer Segment"
]
missing = [column for column in required if column not in df.columns]
if missing:
    st.error("The uploaded CSV is missing required columns: " + ", ".join(missing))
    st.stop()

for col in ["Sales", "Profit", "Discount", "Shipping Cost"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Sales", f"{df['Sales'].sum():,.0f}")
c2.metric("Total Profit", f"{df['Profit'].sum():,.0f}")
c3.metric("Total Orders", f"{df['Order ID'].nunique():,}")
c4.metric("Average Discount", f"{df['Discount'].mean():.1%}")

st.subheader("AI Feature 1 — Automatic Business Insights")
for insight in generate_business_insights(df):
    st.write("• " + insight)
st.caption("These explainable insights are generated from dataset calculations; they are not LLM-generated text.")

st.subheader("AI Feature 2 — Monthly Sales Forecast")
if st.button("Train forecast and predict next 3 months", type="primary"):
    with st.spinner("Training a Random Forest model..."):
        try:
            _, metrics, future = train_and_evaluate(df)
        except Exception as exc:
            st.error(f"Could not generate the forecast: {exc}")
        else:
            st.write("**Holdout evaluation** (latest months kept out of training)")
            m1, m2, m3 = st.columns(3)
            m1.metric("MAE", f"{metrics['MAE']:,.0f}")
            m2.metric("RMSE", f"{metrics['RMSE']:,.0f}")
            m3.metric("R²", f"{metrics['R2']:.3f}")
            st.dataframe(future, use_container_width=True)
            st.caption("Educational baseline forecast only. Forecast quality depends on the uploaded data and should not be treated as guaranteed.")

st.subheader("Monthly Sales Trend")
monthly = df.dropna(subset=["Order Date"]).set_index("Order Date")["Sales"].resample("MS").sum()
st.line_chart(monthly)
