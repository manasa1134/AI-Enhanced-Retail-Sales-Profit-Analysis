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
        **_extra_metrics(df),
    }


def _extra_metrics(df: pd.DataFrame) -> dict:
    """More aggregated views (no individual rows) so follow-up questions can be answered."""
    out = {}
    sales_total = float(df["Sales"].sum())
    loss = df[df["Profit"] < 0]
    out["loss_making"] = {
        "rows": int(len(loss)),
        "share_of_rows_percent": round(len(loss) / len(df) * 100, 2) if len(df) else None,
        "sales": round(float(loss["Sales"].sum()), 2),
        "total_loss": round(float(loss["Profit"].sum()), 2),
        "share_of_sales_percent": round(float(loss["Sales"].sum()) / sales_total * 100, 2) if sales_total else None,
    }
    bands = pd.cut(df["Discount"], [-0.001, 0.0, 0.05, 0.10, 1.0], labels=["0%", "0-5%", "5-10%", ">10%"])
    out["profit_by_discount_band"] = (
        df.groupby(bands, observed=True).agg(rows=("Profit", "size"), sales=("Sales", "sum"), profit=("Profit", "sum"))
        .round(2).to_dict(orient="index")
    )
    out["segment_performance"] = df.groupby("Customer Segment").agg(
        sales=("Sales", "sum"), profit=("Profit", "sum")).round(2).to_dict(orient="index")
    if "Ship Mode" in df:
        out["ship_mode_performance"] = df.groupby("Ship Mode").agg(
            sales=("Sales", "sum"), profit=("Profit", "sum"), shipping_cost=("Shipping Cost", "sum")
        ).round(2).to_dict(orient="index")
    if "Product Sub-Category" in df:
        sub = df.groupby("Product Sub-Category").agg(sales=("Sales", "sum"), profit=("Profit", "sum")).round(2)
        out["worst_sub_categories_by_profit"] = sub.nsmallest(5, "profit").to_dict(orient="index")
        out["best_sub_categories_by_profit"] = sub.nlargest(5, "profit").to_dict(orient="index")
    out["region_profit"] = df.groupby("Region")["Profit"].sum().round(2).sort_values().to_dict()
    out["yearly_sales_profit"] = (
        df.assign(year=df["Order Date"].dt.year.astype(str)).groupby("year")
        .agg(sales=("Sales", "sum"), profit=("Profit", "sum")).round(2).to_dict(orient="index")
    )
    return out


def generate_ai_business_insights(df: pd.DataFrame, api_key: str) -> str:
    """Generate a concise, evidence-based report using the Gemini API."""
    client = genai.Client(api_key=api_key)
    metrics = _summarize(df)
    prompt = (
        "You are a careful retail business analyst. Analyse only the JSON metrics below. "
        "Write in clear, simple business English using exactly these headings: Key Findings, "
        "Risks to Check, Recommended Actions, Questions for Further Analysis. Give 3-5 specific "
        "points under the first three headings, using numbers from the data where useful. "
        "Under 'Questions for Further Analysis', write 3-4 questions and answer EACH one "
        "immediately underneath it in a line starting with 'Answer:'. Base every answer on the "
        "metrics provided and quote the supporting numbers. If the metrics cannot answer a "
        "question, write 'Answer: The provided data is not enough to answer this' and say which "
        "extra data would be needed. Do not invent causes, claim causation, or pretend a "
        "recommendation has been tested.\n\n"
        "Aggregated dataset metrics:\n" + json.dumps(metrics, ensure_ascii=False, default=str)
    )
    model_name = os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL
    response = client.models.generate_content(model=model_name, contents=prompt)
    result = (response.text or "").strip()
    if not result:
        raise RuntimeError("Gemini returned an empty response.")
    return result
