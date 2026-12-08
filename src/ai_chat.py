"""AI Data Analyst chatbot (Gemini) that answers questions about the *filtered* data.

Privacy: Gemini never receives individual rows. It gets a small aggregated overview and a
single tool, ``query_data``, that returns grouped totals only (max 25 groups). Customer names,
order IDs and row IDs cannot be used for grouping or filtering.
"""
import json
import os

import pandas as pd
from google import genai
from google.genai import types

DEFAULT_MODEL = "gemini-3.5-flash-lite"
MAX_GROUPS = 25
MAX_HISTORY_TURNS = 8

# Friendly name -> column (None = derived from Order Date).
GROUPABLE = {
    "region": "Region",
    "province": "Province",
    "product category": "Product Category",
    "category": "Product Category",
    "product sub-category": "Product Sub-Category",
    "sub-category": "Product Sub-Category",
    "subcategory": "Product Sub-Category",
    "customer segment": "Customer Segment",
    "segment": "Customer Segment",
    "ship mode": "Ship Mode",
    "order priority": "Order Priority",
    "priority": "Order Priority",
    "product name": "Product Name",
    "product": "Product Name",
    "product container": "Product Container",
    "year": "__year__",
    "quarter": "__quarter__",
    "month": "__month__",
}
METRICS = {
    "sales": "Sales",
    "profit": "Profit",
    "discount": "Discount",
    "shipping cost": "Shipping Cost",
    "order quantity": "Order Quantity",
    "quantity": "Order Quantity",
    "unit price": "Unit Price",
}
AGGREGATIONS = {"sum", "mean", "count", "min", "max"}
SPECIAL_METRICS = {"orders": "number of distinct orders", "profit margin": "profit / sales in percent", "records": "number of rows"}


def _dimension_series(df: pd.DataFrame, key: str):
    """Return (column name, series) for a groupable dimension, or None if unavailable."""
    column = GROUPABLE.get(str(key).strip().lower())
    if column is None:
        return None
    if column == "__year__":
        return "Year", df["Order Date"].dt.year.astype(str)
    if column == "__quarter__":
        return "Quarter", df["Order Date"].dt.year.astype(str) + "-Q" + df["Order Date"].dt.quarter.astype(str)
    if column == "__month__":
        return "Month", df["Order Date"].dt.to_period("M").astype(str)
    if column not in df.columns:
        return None
    return column, df[column].astype(str)


def run_query(
    df: pd.DataFrame,
    group_by: str = "",
    metric: str = "sales",
    aggregation: str = "sum",
    filter_column: str = "",
    filter_value: str = "",
    top_n: int = 10,
    ascending: bool = False,
) -> dict:
    """Aggregate the data and return grouped results only. Never returns raw rows."""
    try:
        work = df
        notes = []

        if filter_column and str(filter_value).strip():
            dim = _dimension_series(work, filter_column)
            if dim is None:
                return {"error": "Cannot filter by '" + str(filter_column) + "'. Allowed: " + ", ".join(sorted(set(GROUPABLE)))}
            _, series = dim
            wanted = str(filter_value).strip().lower()
            mask = series.str.lower() == wanted
            if not mask.any():
                options = sorted(series.unique())[:30]
                return {"error": "No rows where " + str(filter_column) + " = '" + str(filter_value) + "'. Valid values include: " + ", ".join(options)}
            work = work[mask]
            notes.append("filtered to " + str(filter_column) + " = " + str(filter_value))

        keys = [k.strip() for k in str(group_by).split(",") if k.strip()][:2]
        group_cols = []
        frame = pd.DataFrame(index=work.index)
        for key in keys:
            dim = _dimension_series(work, key)
            if dim is None:
                return {"error": "Cannot group by '" + key + "'. Allowed: " + ", ".join(sorted(set(GROUPABLE)))}
            name, series = dim
            frame[name] = series
            group_cols.append(name)

        metric_key = str(metric).strip().lower()
        agg = str(aggregation).strip().lower() or "sum"
        top_n = max(1, min(int(top_n or 10), MAX_GROUPS))

        def compute(sub: pd.DataFrame):
            """Compute the metric on a (sub-)frame, returning a scalar."""
            if metric_key == "orders":
                return sub["Order ID"].nunique()
            if metric_key == "records":
                return len(sub)
            if metric_key == "profit margin":
                total = sub["Sales"].sum()
                return round(sub["Profit"].sum() / total * 100, 2) if total else None
            return getattr(sub[METRICS[metric_key]], agg)()

        if metric_key not in SPECIAL_METRICS and metric_key not in METRICS:
            return {"error": "Unknown metric '" + str(metric) + "'. Allowed: " + ", ".join(sorted(set(METRICS) | set(SPECIAL_METRICS)))}
        if metric_key not in SPECIAL_METRICS and agg not in AGGREGATIONS:
            return {"error": "Unknown aggregation '" + agg + "'. Allowed: " + ", ".join(sorted(AGGREGATIONS))}
        label = metric_key if metric_key in SPECIAL_METRICS else agg + " of " + METRICS[metric_key]

        if not group_cols:
            value = compute(work)
            return {"metric": label, "rows_considered": int(len(work)), "result": _clean(value), "notes": notes}

        rows = []
        grouped = work.groupby([frame[c] for c in group_cols], sort=False)
        for key_values, sub in grouped:
            key_values = key_values if isinstance(key_values, tuple) else (key_values,)
            record = {c: str(v) for c, v in zip(group_cols, key_values)}
            record["value"] = _clean(compute(sub))
            rows.append(record)
        rows = [r for r in rows if r["value"] is not None]
        rows.sort(key=lambda r: r["value"], reverse=not ascending)
        return {
            "metric": label,
            "group_by": group_cols,
            "total_groups": len(rows),
            "rows": rows[:top_n],
            "rows_considered": int(len(work)),
            "notes": notes,
        }
    except Exception as exc:  # returned to the model so it can correct itself
        return {"error": str(exc)}


def _clean(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number != number:
        return None
    return round(number, 2)


def _breakdown(df: pd.DataFrame, column: str, limit: int = 30) -> dict:
    if column not in df.columns:
        return {}
    g = df.groupby(column).agg(sales=("Sales", "sum"), profit=("Profit", "sum"), orders=("Order ID", "nunique"))
    g["profit_margin_percent"] = (g["profit"] / g["sales"].where(g["sales"] != 0) * 100)
    g = g.sort_values("sales", ascending=False).head(limit).round(2)
    return {str(k): {c: (None if v != v else float(v)) for c, v in row.items()} for k, row in g.to_dict(orient="index").items()}


def _overview(df: pd.DataFrame) -> str:
    year = df.assign(Year=df["Order Date"].dt.year.astype(str))
    info = {
        "rows_in_current_filtered_data": int(len(df)),
        "date_range": [str(df["Order Date"].min().date()), str(df["Order Date"].max().date())],
        "total_sales": round(float(df["Sales"].sum()), 2),
        "total_profit": round(float(df["Profit"].sum()), 2),
        "distinct_orders": int(df["Order ID"].nunique()),
        "breakdowns_sales_profit_margin_orders": {
            "Region": _breakdown(df, "Region"),
            "Province": _breakdown(df, "Province"),
            "Product Category": _breakdown(df, "Product Category"),
            "Product Sub-Category": _breakdown(df, "Product Sub-Category"),
            "Customer Segment": _breakdown(df, "Customer Segment"),
            "Ship Mode": _breakdown(df, "Ship Mode"),
            "Order Priority": _breakdown(df, "Order Priority"),
            "Year": _breakdown(year, "Year"),
        },
    }
    return json.dumps(info, ensure_ascii=False)


SYSTEM_PROMPT = (
    "You are an AI data analyst for a retail sales dataset. The user's dashboard filters have "
    "already been applied, so you are analysing only the filtered data described below. "
    "Always use the query_data tool to get numbers; never guess or use outside knowledge for "
    "figures. You may call the tool several times (for example to compare groups). Answer "
    "concisely in simple business English, quote the exact numbers you retrieved, and use a "
    "small markdown table when comparing several groups. If a question cannot be answered "
    "with the available fields (Sales, Profit, Discount, Shipping Cost, Order Quantity, "
    "Unit Price, orders, and the dimensions region, province, category, sub-category, "
    "segment, ship mode, order priority, product, year/quarter/month), say so plainly. "
    "Do not claim causes; describe what the data shows. You cannot see individual customers "
    "or orders. Currency is not specified in the data, so do not add currency symbols.\n\n"
    "Overview of the filtered data (JSON):\n"
)


def _tool_declaration():
    """Explicit function declaration (no reliance on automatic schema generation)."""
    string = lambda desc: types.Schema(type=types.Type.STRING, description=desc)
    return types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="query_data",
                description=(
                    "Aggregate the filtered retail data and return grouped results (never raw rows). "
                    "Use it for every number you quote. Returns {rows: [...]} or {error: ...}."
                ),
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "group_by": string(
                            "One or two comma-separated dimensions, e.g. 'region' or 'region, category'. "
                            "Allowed: region, province, category, sub-category, segment, ship mode, "
                            "order priority, product, year, quarter, month. Empty for one overall number."
                        ),
                        "metric": string(
                            "sales, profit, discount, shipping cost, quantity, unit price, orders "
                            "(distinct orders), records (row count) or 'profit margin' (percent)."
                        ),
                        "aggregation": string("sum, mean, count, min or max. Ignored for orders, records, profit margin."),
                        "filter_column": string("Optional dimension to restrict rows to (same names as group_by)."),
                        "filter_value": string("Value to keep for filter_column, e.g. 'West' or '2011'."),
                        "top_n": types.Schema(type=types.Type.INTEGER, description="Max groups to return, 1 to 25 (default 10)."),
                        "ascending": types.Schema(
                            type=types.Type.BOOLEAN, description="True lists smallest first (worst performers)."
                        ),
                    },
                ),
            )
        ]
    )


def _call_tool(df: pd.DataFrame, args) -> dict:
    args = dict(args or {})
    allowed = {"group_by", "metric", "aggregation", "filter_column", "filter_value", "top_n", "ascending"}
    clean = {k: v for k, v in args.items() if k in allowed}
    if "top_n" in clean:
        try:
            clean["top_n"] = int(clean["top_n"])
        except (TypeError, ValueError):
            clean["top_n"] = 10
    return run_query(df, **clean)


def _contents(history: list, question: str) -> list:
    turns = [m for m in history if m.get("role") in ("user", "assistant") and m.get("content")]
    turns = turns[-(MAX_HISTORY_TURNS * 2):]
    contents = []
    for m in turns:
        role = "user" if m["role"] == "user" else "model"
        contents.append(types.Content(role=role, parts=[types.Part(text=str(m["content"]))]))
    contents.append(types.Content(role="user", parts=[types.Part(text=question)]))
    return contents


MAX_TOOL_ROUNDS = 6


def ask_data_analyst(df: pd.DataFrame, api_key: str, history: list, question: str):
    """Answer a question about the filtered data. Returns (answer_text, note).

    ``note`` is None normally, or a short message when the query tool could not be used and
    the answer came from the pre-computed overview only (so the UI can show the real reason).
    """
    client = genai.Client(api_key=api_key)
    model_name = os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL
    system = SYSTEM_PROMPT + _overview(df)
    contents = _contents(history, question)

    try:
        config = types.GenerateContentConfig(system_instruction=system, tools=[_tool_declaration()], temperature=0.2)
        for _ in range(MAX_TOOL_ROUNDS):
            response = client.models.generate_content(model=model_name, contents=contents, config=config)
            candidate = response.candidates[0] if getattr(response, "candidates", None) else None
            parts = list(candidate.content.parts or []) if candidate is not None and candidate.content else []
            calls = [p.function_call for p in parts if getattr(p, "function_call", None)]
            if not calls:
                text = (response.text or "").strip()
                if not text:
                    raise RuntimeError("Gemini returned an empty response.")
                return text, None
            # Keep the full model turn (it carries thought signatures), then answer every call.
            contents.append(candidate.content)
            results = [
                types.Part.from_function_response(name=call.name, response={"result": _call_tool(df, call.args)})
                for call in calls
            ]
            contents.append(types.Content(role="user", parts=results))
        raise RuntimeError("The analyst needed too many data lookups for one question.")
    except Exception as tool_error:
        # Fallback: answer from the pre-computed breakdowns only. If this also fails
        # (e.g. invalid API key) the original error is raised for the UI to show.
        try:
            config = types.GenerateContentConfig(
                system_instruction=system
                + "\n\nThe query tool is unavailable right now. Answer ONLY from the breakdown tables "
                "in the overview above (they include sales, profit, profit margin and orders per "
                "group). If the overview cannot answer, say what detail is missing.",
                temperature=0.2,
            )
            response = client.models.generate_content(model=model_name, contents=_contents(history, question), config=config)
            text = (response.text or "").strip()
        except Exception:
            raise tool_error
        if not text:
            raise tool_error
        return text, "Live data lookup unavailable, answered from summary tables. Reason: " + str(tool_error)[:300]
