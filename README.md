# AI-Enhanced Retail Sales & Profit Analysis

An interactive retail analytics portfolio project built with Python, Streamlit, Plotly, Pandas, Scikit-learn and Gemini. The dashboard combines descriptive analytics, a Random Forest sales-forecast baseline, optional generative-AI explanations and downloadable business reports.

## Live dashboard

https://ai-enhanced-retail-sales-profit-analysis-3v3z73ugx2wwaq8bcxpee.streamlit.app/

## Features

### Executive dashboard
- KPI cards for total sales, total profit, profit margin, unique orders, average discount and shipping cost.
- Interactive sales and profit charts by region, category, customer segment, product, month and year.
- Top products, shipping-mode comparison and region/category heatmap.
- Sidebar filters for date, region, category, sub-category, customer segment, ship mode, priority, province, discount, profit type and product search.
- Calculated business insights based on the selected data.

### Advanced analytics studio
- **Discount vs profit:** compares sales, profit and profit margin across discount bands. The charts show association, not proven causation.
- **Sales growth:** month-over-month and year-over-year sales/profit growth with trend charts.
- **Customer analytics:** one-time vs repeat customer counts, repeat-customer rate and top customers by sales, using the workbook's Customer Name field.
- **Product profitability:** top and lowest-profit products, sales, profit, order count and profit margin.
- **Data quality monitor:** reports source row count, duplicate rows removed, missing values and remaining records after required-field cleaning.
- **Excel export:** multi-sheet workbook with executive summary, data quality, discount analysis, product profitability, customer analysis (when available) and filtered records.
- **PDF export:** compact executive report with KPI summary, data-quality checks, discount analysis, product ranking and recent monthly performance.

### AI and forecasting
- **Gemini AI Business Insights:** generates evidence-based findings, risks to check and recommendations from aggregated metrics.
- **AI Data Analyst chatbot:** asks questions about the currently filtered data and uses an aggregation tool for numeric answers. Individual customer/order rows are not sent to Gemini.
- **Random Forest forecast:** three-month sales forecast baseline with holdout metrics. The forecast uses the currently selected dashboard data and needs roughly 30 months of monthly history for its lag features.

## Project structure

~~~text
.
├── app.py
├── data/
│   ├── retail_sales.xlsx
│   └── DATASET_SOURCE.md
├── src/
│   ├── analysis.py
│   ├── advanced_analytics.py
│   ├── ai_chat.py
│   ├── ai_insights.py
│   ├── dashboard_ui.py
│   └── forecast.py
├── docs/
├── reports/
├── requirements.txt
└── DEPLOYMENT.md
~~~

## Run locally

1. Clone this repository.
2. Ensure the workbook is available at data/retail_sales.xlsx. The app expects a worksheet named Cleaned_Data.
3. Install packages:

   ~~~bash
   pip install -r requirements.txt
   ~~~

4. Start Streamlit:

   ~~~bash
   streamlit run app.py
   ~~~

The dashboard's non-AI analytics and report exports work without a Gemini API key.

## Enable Gemini

Create an API key in Google AI Studio. Set it as an environment variable named GEMINI_API_KEY, or add it to Streamlit Community Cloud under **App settings → Secrets**:

~~~toml
GEMINI_API_KEY = "your-real-api-key"
~~~

Never commit a real API key to GitHub or share it in screenshots or chat. If Gemini is not configured, the standard dashboard, forecasting, analytics and report downloads remain available.

Optional model override:

~~~toml
GEMINI_MODEL = "gemini-3.5-flash-lite"
~~~

## Dataset and privacy notes

- The application reads the Excel workbook directly with Pandas/openpyxl; no CSV conversion is required.
- The source workbook is described in data/DATASET_SOURCE.md. It is a mentor-provided workbook, not independently verified official company data.
- The dashboard can display customer names in the local customer analytics tab and downloadable reports. Review/anonymize the workbook before making a public repository or deployment if it contains personal or confidential information.
- Gemini features send aggregated metrics only; they do not send individual customer names, order IDs or raw transaction rows.
- Do not commit private API keys or confidential source data.

## Methodology and limitations

- Profit margin is calculated as total profit divided by total sales.
- Repeat customer means a customer name associated with more than one distinct order in the filtered dataset. This is a simple repeat-purchase indicator, not a full RFM model.
- Discount bands are descriptive comparisons; they do not establish that a discount caused a profit change.
- Month-over-month growth compares a month with the previous month available in the filtered dataset.
- Random Forest forecasting is an educational baseline, not a guaranteed prediction. Review MAE, RMSE and R² before interpreting it.
- AI output can be incorrect. Verify recommendations against the underlying data and business context.

## Technologies

Python · Streamlit · Pandas · NumPy · Plotly · Scikit-learn · Google Gemini API · OpenPyXL · ReportLab

## Author

Manasa Kannemoni
