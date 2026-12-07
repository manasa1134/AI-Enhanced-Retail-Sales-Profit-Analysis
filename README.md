# AI-Enhanced Retail Sales & Profit Analysis

A beginner-friendly Data Analyst project based on the mentor's Retail Sales & Profit Analysis brief.

## Dataset status
The original workbook supplied for this assignment is an Excel `.xlsx` file. The Streamlit app reads `data/retail_sales.xlsx` directly; CSV conversion is not required. The workbook has 8,399 rows and 21 columns in its first worksheet. **The Excel workbook itself is not yet committed to this repository**; it must be added at `data/retail_sales.xlsx` before running the app. The mentor brief is transcribed in `docs/mentor_project_requirements.md`.

## Features
- KPI cards: Total Sales, Total Profit, Total Orders, Average Discount and Shipping Cost.
- Sales by Region and Product Category.
- Top 10 products by sales and Profit by Customer Segment.
- Monthly Sales Trend and interactive filters.
- Calculated business insights.
- Optional three-month Random Forest sales forecast with holdout evaluation.

## Run locally
Place the original Excel workbook at `data/retail_sales.xlsx`, install dependencies with `pip install -r requirements.txt`, then run `streamlit run app.py`.

## Forecast caveat
Business insights are transparent calculations, not generative-AI output. The forecast is an educational Random Forest baseline. The dataset has only 48 monthly periods, so accuracy may be limited; do not treat it as a guaranteed business prediction.
