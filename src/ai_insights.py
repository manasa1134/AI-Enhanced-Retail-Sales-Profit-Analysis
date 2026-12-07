"""Gemini-powered business commentary based on aggregated retail metrics."""
import json
import os
import pandas as pd
from google import genai

# Override without code changes by setting GEMINI_MODEL (env var or Streamlit secret).
DEFAULT_MODEL = "gemini-3.5-flash-lite"


def _summarize(df: pd.DataFrame) -> dict:
    monthly = (
        df.assign(month=df["Order Date"].dt.to_period("M").astype(str))
        .groupby("month")["Sales"].sum()
        .tail(6)
        .round(2)
        .to_dict()
    )
    by_region = df.groupby("Region")["Sales"].sum().sort_values(ascending=False).head(8).round(2).to_dict()
    by_category = df.groupby("Product Category").agg(
        sales=("Sales", "sum"), profit=("Profit", "sum")
    ).round(2).to_dict(orient="index")
    by_product = df.groupby("Product Name").agg(
        sales=("Sales", "sum"), profit=("Profit", "sum")
    ).sort_values("sales", ascending=False).head(8).round(2).to_dict(orient="index")
    return {
        "records": int(len(df)),
        "orders": int(df["Order ID"].nunique()),
        "total_sales": round(float(df["Sales"].sum()), 2),
        "total_profit": round(float(df["Profit"].sum()), 2),
        "profit_margin_percent": round(float(df["Profit"].sum() / df["Sales"].sum() * 100), 2) if df["Sales"].sum() else None,
        "average_discount_percent": round(float(df["Discount"].mean() * 100), 2),
        "total_shipping_cost": round(float(df["Shipping Cost"].sum()), 2),
        "sales_by_region": by_region,
        "category_performance": by_category,
        "top_products": by_product,
        "recent_monthly_sales": monthly,
    }


def generate_ai_business_insights(df: pd.DataFrame, api_key: str) -> str:
    """Generate a concise, evidence-based report using the Gemini API."""
    client = genai.Client(api_key=api_key)
    metrics = _summarize(df)
    prompt = (
        "You are a careful retail business analyst. Analyse only the JSON metrics below. "
        "Write in clear, simple business English with headings: Key Findings, Risks to Check, "
        "Recommended Actions, Questions for Further Analysis. Give 3-5 specific points. "
        "Use numbers from the data where useful. Do not invent causes, claim causation, or "
        "pretend a recommendation has been tested. If evidence is insufficient, say so.\n\n"
        "Aggregated dataset metrics:\n" + json.dumps(metrics, ensure_ascii=False, default=str)
    )
    model_name = os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL
    response = client.models.generate_content(model=model_name, contents=prompt)
    result = (response.text or "").strip()
    if not result:
        raise RuntimeError("Gemini returned an empty response.")
    return result
