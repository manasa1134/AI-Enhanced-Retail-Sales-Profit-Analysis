# AI-Enhanced Retail Sales & Profit Analysis

A beginner-friendly retail analytics portfolio project with an interactive Streamlit dashboard, a Random Forest sales forecast baseline, and an optional Gemini-powered AI business analyst.

## Features
- KPI cards: Total Sales, Total Profit, Total Orders, Average Discount and Shipping Cost.
- Sales by Region and Product Category.
- Top 10 products by sales and Profit by Customer Segment.
- Monthly Sales Trend with interactive Region, Category and Date filters.
- Transparent calculated business insights from the filtered data.
- **Gemini AI Business Analyst:** generates a written explanation of findings, risks and recommendations from aggregated metrics. It does not send individual customer/order rows.
- Optional three-month Random Forest sales forecast with holdout evaluation.

## Project setup
1. Add the original Excel workbook to `data/retail_sales.xlsx`.
2. Install dependencies: `pip install -r requirements.txt`.
3. Run: `streamlit run app.py`.

## Enable the AI feature
The dashboard works without an API key; the Gemini feature needs a free/paid Google AI Studio API key:
1. Create an API key in Google AI Studio.
2. Set an environment variable named `GEMINI_API_KEY` to that key, or add it to Streamlit secrets.
3. Restart the app and click **Generate AI insights**.

For Streamlit Cloud, open the app's **Settings → Secrets** and add:
```toml
GEMINI_API_KEY = "paste-your-key-here"
```
Never commit your real API key to GitHub.

## Forecast and AI limitations
- The Random Forest model is an educational baseline, not a guaranteed prediction.
- Gemini output is AI-generated commentary based on aggregate metrics. Verify recommendations against business context before acting.
- The AI feature requires a valid Gemini API key and internet access.
- The app expects the original workbook at `data/retail_sales.xlsx`; that workbook must be uploaded separately if it is not present in the repository.
