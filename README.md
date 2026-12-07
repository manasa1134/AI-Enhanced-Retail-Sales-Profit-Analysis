# AI-Enhanced Retail Sales & Profit Analysis

A beginner-friendly Data Analyst project based on the mentor's Retail Sales & Profit Analysis brief.

## Dataset
The app reads the original Excel workbook directly from `data/retail_sales.xlsx`. No CSV conversion is required. The first worksheet contains 8,399 rows and 21 columns. The mentor brief is included in `docs/mentor_project_requirements.docx`.

## Features
- KPI cards: Total Sales, Total Profit, Total Orders, Average Discount and Shipping Cost.
- Sales by Region and Product Category.
- Top 10 products by sales and Profit by Customer Segment.
- Monthly Sales Trend and interactive filters.
- Calculated business insights.
- Optional three-month Random Forest sales forecast with holdout evaluation.

## Run locally
Install dependencies with `pip install -r requirements.txt`, then run `streamlit run app.py`.

## Forecast caveat
Business insights are transparent calculations, not generative-AI output. The forecast is an educational Random Forest baseline. The dataset has only 48 monthly periods, so accuracy may be limited; do not treat it as a guaranteed business prediction.
