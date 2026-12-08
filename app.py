from pathlib import Path
import os

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

from src.analysis import apply_filters, build_insights, date_preset_range, load_data, load_data_with_quality
from src.advanced_analytics import (discount_profit_analysis, monthly_growth_analysis, customer_analysis, product_profitability, yearly_growth_analysis, build_excel_report, build_pdf_report)
import plotly.express as px
from src.ai_insights import generate_ai_business_insights
from src.ai_chat import ask_data_analyst
from src.forecast import forecast_next_months
from src import dashboard_ui as ui


st.set_page_config(
    page_title="AI-Enhanced Retail Sales & Profit Analysis",
    page_icon="📊",
    layout="wide",
)

st.markdown(ui.APP_CSS, unsafe_allow_html=True)


def get_api_key():
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        try:
            key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
        except Exception:
            key = ""
    return key


df, data_quality = load_data_with_quality(Path(__file__).parent / "data" / "retail_sales.xlsx")

FILTER_KEYS = [
    "f_preset", "f_dates", "f_regions", "f_categories", "f_subcats", "f_segments",
    "f_ship", "f_priority", "f_province", "f_discount", "f_profit", "f_product",
]


def reset_filters():
    for key in FILTER_KEYS:
        st.session_state.pop(key, None)


def all_values(column):
    return sorted(df[column].dropna().astype(str).unique()) if column in df.columns else []


min_date, max_date = df["Order Date"].min().date(), df["Order Date"].max().date()
years = sorted(df["Order Date"].dt.year.unique())
presets = ["All time", "Last 12 months", "Last 6 months", "Last 3 months"] + [str(int(y)) for y in years] + ["Custom range"]
disc_lo, disc_hi = float(df["Discount"].min()), float(df["Discount"].max())

with st.sidebar:
    st.header("Filters")
    st.button("Reset all filters", on_click=reset_filters, use_container_width=True)

    preset = st.selectbox("Date range", presets, key="f_preset")
    if preset == "Custom range":
        picked = st.date_input(
            "Order date range", value=(min_date, max_date), min_value=min_date, max_value=max_date, key="f_dates"
        )
        if isinstance(picked, (tuple, list)) and len(picked) == 2:
            start, end = picked
        else:
            st.info("Select both a start and an end date.")
            st.stop()
    else:
        start, end = date_preset_range(df, preset)
        st.caption(str(start) + " to " + str(end))

    regions = st.multiselect("Region", all_values("Region"), default=all_values("Region"), key="f_regions")
    categories = st.multiselect(
        "Product Category", all_values("Product Category"), default=all_values("Product Category"), key="f_categories"
    )

    with st.expander("More filters"):
        subcats = st.multiselect(
            "Product Sub-Category", all_values("Product Sub-Category"),
            default=all_values("Product Sub-Category"), key="f_subcats",
        )
        segments = st.multiselect(
            "Customer Segment", all_values("Customer Segment"), default=all_values("Customer Segment"), key="f_segments"
        )
        ship_modes = st.multiselect(
            "Ship Mode", all_values("Ship Mode"), default=all_values("Ship Mode"), key="f_ship"
        )
        priorities = st.multiselect(
            "Order Priority", all_values("Order Priority"), default=all_values("Order Priority"), key="f_priority"
        )
        provinces = st.multiselect(
            "Province", all_values("Province"), default=all_values("Province"), key="f_province"
        )
        discount_range = st.slider(
            "Discount range", min_value=disc_lo, max_value=disc_hi, value=(disc_lo, disc_hi),
            step=0.01, format="%.2f", key="f_discount",
        )
        profit_type = st.radio(
            "Profit type", ["All", "Profitable only", "Loss-making only"], key="f_profit"
        )
        product_search = st.text_input("Search product name", key="f_product", placeholder="e.g. Chair")

data = apply_filters(
    df,
    regions=regions,
    categories=categories,
    start=start,
    end=end,
    subcategories=subcats,
    segments=segments,
    ship_modes=ship_modes,
    priorities=priorities,
    provinces=provinces,
    discount_range=discount_range,
    profit_type=profit_type,
    product_search=product_search,
)
if data.empty:
    st.warning("No records match the selected filters. Try widening them or use 'Reset all filters'.")
    st.stop()

# Summary of the filters that are narrowing the data
active_filters = []
if preset != "All time":
    active_filters.append("Dates: " + str(start) + " to " + str(end))
for label, chosen, column in (
    ("Region", regions, "Region"), ("Category", categories, "Product Category"),
    ("Sub-Category", subcats, "Product Sub-Category"), ("Segment", segments, "Customer Segment"),
    ("Ship mode", ship_modes, "Ship Mode"), ("Priority", priorities, "Order Priority"),
    ("Province", provinces, "Province"),
):
    if len(chosen) != len(all_values(column)):
        active_filters.append(label + ": " + str(len(chosen)) + " of " + str(len(all_values(column))))
if (discount_range[0], discount_range[1]) != (disc_lo, disc_hi):
    active_filters.append("Discount " + format(discount_range[0], ".0%") + "-" + format(discount_range[1], ".0%"))
if profit_type != "All":
    active_filters.append(profit_type)
if product_search.strip():
    active_filters.append("Product contains '" + product_search.strip() + "'")

st.markdown(
    ui.hero_html(
        "AI-Enhanced Retail Sales & Profit Analysis",
        "Interactive retail analytics with calculated business insights, sales forecasting "
        "and optional Gemini-powered recommendations.",
        [
            format(len(data), ",") + " records",
            str(start) + " to " + str(end),
            (str(len(active_filters)) + " filters active") if active_filters else "No filters applied",
        ],
    ),
    unsafe_allow_html=True,
)

if active_filters:
    st.caption("Active filters: " + "  |  ".join(active_filters))

# KPI cards (HTML/CSS)
st.markdown(ui.kpi_cards_html(data), unsafe_allow_html=True)

# Interactive charts (self-contained HTML/CSS/JavaScript)
st.markdown(
    ui.section_header_html("📊", "Sales & Profit Dashboard", "Interactive charts for the selected filters"),
    unsafe_allow_html=True,
)
components.html(ui.charts_html(data), height=ui.CHARTS_HEIGHT, scrolling=True)

# Rule-based insights calculated from the filtered data
st.markdown(
    ui.section_header_html("💡", "Calculated Business Insights"), unsafe_allow_html=True
)
st.markdown(ui.insights_html(build_insights(data)), unsafe_allow_html=True)
st.caption("These insights are calculated directly from the filtered dataset.")

# Sales forecast
st.markdown(ui.section_header_html("🔮", "Three-Month Sales Forecast"), unsafe_allow_html=True)
st.write(
    "Random Forest baseline using the currently filtered data. Forecast values are educational estimates, "
    "not guaranteed predictions; the model needs roughly 30 months of monthly history for its lag features."
)
if st.button("Generate forecast"):
    try:
        forecast, scores = forecast_next_months(data, 3)
        st.markdown(ui.forecast_cards_html(forecast, scores), unsafe_allow_html=True)
        with st.expander("View forecast table"):
            st.dataframe(forecast, use_container_width=True, hide_index=True)
    except ValueError as exc:
        st.warning(str(exc))


# ---------------- Advanced Analytics Studio ----------------
st.markdown("""
<style>
.block-container {max-width: 1480px; padding-top: 1.35rem; padding-bottom: 3rem;}
[data-testid="stMetric"] {background: linear-gradient(145deg,#ffffff,#f4f7ff); border: 1px solid #e4e9f4; padding: 14px 16px; border-radius: 15px; box-shadow: 0 4px 16px rgba(25,45,90,.055);}
[data-testid="stTabs"] button {font-weight: 650; padding-top: 10px; padding-bottom: 10px;}
div[data-testid="stExpander"] {border: 1px solid #e4e9f4; border-radius: 15px; overflow: hidden;}
div[data-testid="stDownloadButton"] button {border-radius: 10px; font-weight: 650;}
</style>
""", unsafe_allow_html=True)

st.divider()
st.markdown(
    ui.section_header_html(
        "✨", "Advanced Analytics Studio",
        "Explore discount performance, growth, customer behaviour, product profitability and downloadable reports."
    ),
    unsafe_allow_html=True,
)

discount_df = discount_profit_analysis(data)
growth_df = monthly_growth_analysis(data)
yearly_df = yearly_growth_analysis(data)
customer_df, customer_mix, customer_summary = customer_analysis(data)
product_df = product_profitability(data)

tab_discount, tab_growth, tab_customer, tab_product, tab_quality, tab_reports = st.tabs([
    "🏷️ Discount & Profit",
    "📈 Growth Analysis",
    "👥 Customer Analytics",
    "🏆 Product Profitability",
    "🧹 Data Quality",
    "📥 Reports",
])

with tab_discount:
    st.subheader("Discount impact on profitability")
    st.caption("Compare sales, profit and profit margin across discount bands. This shows association, not proof that discounts caused a change.")
    left, right = st.columns([1.55, 1])
    with left:
        chart = px.bar(
            discount_df, x="Discount Band", y=["Sales", "Profit"], barmode="group",
            title="Sales vs profit by discount band",
            color_discrete_sequence=["#4f46e5", "#10b981"],
        )
        chart.update_layout(template="plotly_white", legend_title_text="", margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(chart, use_container_width=True)
    with right:
        margin_chart = px.line(
            discount_df, x="Discount Band", y="Profit Margin %",
            markers=True, title="Profit margin by discount band",
            color_discrete_sequence=["#f59e0b"],
        )
        margin_chart.update_layout(template="plotly_white", margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(margin_chart, use_container_width=True)
    st.dataframe(discount_df, use_container_width=True, hide_index=True)

with tab_growth:
    st.subheader("Month-over-month sales and profit growth")
    st.caption("Growth compares each month with the immediately previous month in the currently filtered data.")
    valid_growth = growth_df.dropna(subset=["Sales Growth %"])
    if not valid_growth.empty:
        latest = valid_growth.iloc[-1]
        c1, c2 = st.columns(2)
        c1.metric("Latest monthly sales growth", f"{latest['Sales Growth %']:.1f}%")
        c2.metric("Latest monthly profit growth", f"{latest['Profit Growth %']:.1f}%" if pd.notna(latest["Profit Growth %"]) else "N/A")
    growth_chart = px.line(
        growth_df, x="Month", y=["Sales", "Profit"], markers=True,
        title="Monthly sales and profit trend",
        color_discrete_sequence=["#4f46e5", "#10b981"],
    )
    growth_chart.update_layout(template="plotly_white", legend_title_text="", margin=dict(l=10,r=10,t=55,b=10))
    st.plotly_chart(growth_chart, use_container_width=True)
    growth_table = growth_df.copy()
    growth_table["Month"] = growth_table["Month"].dt.strftime("%b %Y")
    st.dataframe(growth_table, use_container_width=True, hide_index=True)

    st.subheader("Year-over-year performance")
    if len(yearly_df) >= 2:
        yearly_chart = px.bar(
            yearly_df, x="Year", y=["Sales", "Profit"], barmode="group",
            title="Annual sales and profit comparison",
            color_discrete_sequence=["#4f46e5", "#10b981"],
        )
        yearly_chart.update_layout(template="plotly_white", legend_title_text="", margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(yearly_chart, use_container_width=True)
        st.dataframe(yearly_df, use_container_width=True, hide_index=True)
    else:
        st.info("At least two years of selected data are needed for year-over-year growth.")

with tab_customer:
    st.subheader("Customer purchase behaviour")
    if customer_df.empty:
        st.info("Customer Name is not available in this workbook, so customer-level analysis cannot be shown.")
    else:
        a, b, c, d = st.columns(4)
        a.metric("Unique customers", f"{customer_summary['customers']:,}")
        b.metric("Repeat customers", f"{customer_summary['repeat_customers']:,}")
        c.metric("Repeat customer rate", f"{customer_summary['repeat_rate']:.1f}%")
        d.metric("Repeat-customer sales", f"{customer_summary['repeat_customer_sales']:,.0f}")
        mix_col, top_col = st.columns([1, 1.5])
        with mix_col:
            mix_chart = px.pie(
                customer_mix, names="Customer Type", values="Customers",
                hole=0.62, title="Repeat vs one-time customers",
                color_discrete_sequence=["#4f46e5", "#14b8a6"],
            )
            mix_chart.update_layout(template="plotly_white", margin=dict(l=5,r=5,t=55,b=5))
            st.plotly_chart(mix_chart, use_container_width=True)
        with top_col:
            top_customers = customer_df.head(10).sort_values("Sales")
            customer_chart = px.bar(
                top_customers, x="Sales", y="Customer Name", orientation="h",
                title="Top 10 customers by sales",
                color="Profit", color_continuous_scale="Teal",
            )
            customer_chart.update_layout(template="plotly_white", margin=dict(l=5,r=5,t=55,b=5))
            st.plotly_chart(customer_chart, use_container_width=True)
        st.caption("Customer rankings are calculated locally from the selected records. Individual customer rows are not sent to Gemini.")
        st.dataframe(customer_df.head(25), use_container_width=True, hide_index=True)

with tab_product:
    st.subheader("Product profitability ranking")
    positive, negative = st.columns(2)
    with positive:
        st.markdown("**Top 10 products by profit**")
        best = product_df.head(10).sort_values("Profit")
        best_chart = px.bar(
            best, x="Profit", y="Product Name", orientation="h",
            color="Profit", color_continuous_scale="Teal",
        )
        best_chart.update_layout(template="plotly_white", showlegend=False, coloraxis_showscale=False, margin=dict(l=5,r=5,t=15,b=5))
        st.plotly_chart(best_chart, use_container_width=True)
    with negative:
        st.markdown("**10 lowest-profit products**")
        worst = product_df.nsmallest(10, "Profit").sort_values("Profit", ascending=False)
        worst_chart = px.bar(
            worst, x="Profit", y="Product Name", orientation="h",
            color="Profit", color_continuous_scale="Reds",
        )
        worst_chart.update_layout(template="plotly_white", showlegend=False, coloraxis_showscale=False, margin=dict(l=5,r=5,t=15,b=5))
        st.plotly_chart(worst_chart, use_container_width=True)
    st.dataframe(product_df.head(50), use_container_width=True, hide_index=True)

with tab_quality:
    st.subheader("Dataset cleaning and quality checks")
    q1, q2, q3 = st.columns(3)
    q1.metric("Rows before cleaning", f"{data_quality['Rows before cleaning']:,}")
    q2.metric("Duplicate rows removed", f"{data_quality['Duplicate rows removed']:,}")
    q3.metric("Rows after cleaning", f"{data_quality['Rows after cleaning']:,}")
    q4, q5, q6 = st.columns(3)
    q4.metric("Missing cells before cleaning", f"{data_quality['Missing cells before cleaning']:,}")
    q5.metric("Rows removed for required-field issues", f"{data_quality['Rows removed for missing/invalid required fields']:,}")
    q6.metric("Missing cells after cleaning", f"{data_quality['Missing cells after cleaning']:,}")
    st.dataframe(
        pd.DataFrame([{"Check": key, "Result": value} for key, value in data_quality.items()]),
        use_container_width=True, hide_index=True,
    )
    st.caption("Quality statistics compare the workbook before and after the app's duplicate removal and required-field cleaning.")

with tab_reports:
    st.subheader("Download your filtered business report")
    st.caption("Reports reflect the filters currently selected in the sidebar.")
    report_summary = {
        "Total Sales": float(data["Sales"].sum()),
        "Total Profit": float(data["Profit"].sum()),
        "Unique Orders": int(data["Order ID"].nunique()),
    }
    try:
        excel_bytes = build_excel_report(data, report_summary, data_quality, discount_df, product_df, customer_df)
        pdf_bytes = build_pdf_report(data, data_quality, discount_df, product_df, growth_df)
        xcol, pcol = st.columns(2)
        with xcol:
            st.download_button(
                "⬇️ Download Excel analysis",
                data=excel_bytes,
                file_name="retail_sales_filtered_analysis.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key="download_excel_advanced",
            )
        with pcol:
            st.download_button(
                "⬇️ Download PDF business report",
                data=pdf_bytes,
                file_name="retail_sales_business_report.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="download_pdf_advanced",
            )
    except Exception as exc:
        st.error("Report generation could not be completed: " + str(exc))


with st.expander("View filtered Excel data"):
    st.dataframe(data, use_container_width=True, hide_index=True)

# AI section is intentionally placed at the bottom of the dashboard.
st.divider()
st.subheader("🤖 AI Business Insights")
st.write(
    "Generate a business-focused explanation of the currently selected data, "
    "including key findings, risks to check, recommended actions, and questions "
    "for further analysis. Only aggregated metrics are sent to Gemini; individual "
    "customer and order rows are not sent."
)

if st.button("Generate AI Business Insights", type="primary"):
    api_key = get_api_key()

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


# ---------------- AI Data Analyst chatbot ----------------
st.divider()
st.markdown(
    ui.section_header_html(
        "💬", "AI Data Analyst Chatbot",
        "Ask questions about the data currently selected by your filters. Gemini only sees "
        "aggregated results (totals by group), never individual customers or orders.",
    ),
    unsafe_allow_html=True,
)

SUGGESTIONS = [
    "Which region has the highest profit margin?",
    "Which sub-categories are losing money?",
    "How did sales change year over year?",
    "Which ship mode earns the most profit?",
    "Top 5 products by profit",
    "Which customer segment buys the most?",
    "Compare sales in 2011 and 2012 by category",
    "Does a higher discount reduce profit?",
]
st.caption("Answers use the filters selected right now; earlier answers may refer to different filters.")
st.session_state.setdefault("chat_messages", [])


def queue_question(text):
    st.session_state["pending_question"] = text


def clear_chat():
    st.session_state["chat_messages"] = []


# --- Ask box: type ANY question about the data ---
with st.form("chat_form", clear_on_submit=True):
    typed = st.text_input(
        "Type your own question",
        key="chat_text",
        placeholder="e.g. Which province has the lowest profit? Compare West and Ontario sales by year...",
    )
    submitted = st.form_submit_button("Ask AI analyst", type="primary")

st.caption("Or click an example:")
for row in (SUGGESTIONS[:4], SUGGESTIONS[4:]):
    for col, text in zip(st.columns(4), row):
        col.button(text, key="sugg_" + text, on_click=queue_question, args=(text,), use_container_width=True)

question = (typed.strip() if submitted and typed else "") or st.session_state.pop("pending_question", None)

if question:
    history = list(st.session_state["chat_messages"])
    api_key = get_api_key()
    if not api_key:
        answer = "Gemini is not configured yet. Add GEMINI_API_KEY in Streamlit Cloud → App settings → Secrets."
        note = None
    else:
        with st.spinner("Analysing the data..."):
            try:
                answer, note = ask_data_analyst(data, api_key, history, question)
            except Exception as exc:
                answer = (
                    "The AI analyst could not answer. Check the Gemini API key, model access "
                    "and network connection. Details: " + str(exc)
                )
                note = None
    if note:
        answer = answer + "\n\n> ⚠️ " + note
    st.session_state["chat_messages"].append({"role": "user", "content": question})
    st.session_state["chat_messages"].append({"role": "assistant", "content": answer})

# Newest question first, so the latest answer is right below the ask box.
messages = st.session_state["chat_messages"]
for i in range(len(messages) - 2, -1, -2):
    for message in messages[i:i + 2]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

if messages:
    st.button("Clear chat", on_click=clear_chat)
