# Deployment guide

## 1. Confirm the dataset

The app expects the Excel workbook at:

~~~text
data/retail_sales.xlsx
~~~

The workbook must contain a worksheet named Cleaned_Data and the columns listed in docs/mentor_project_requirements.md. Keep the .xlsx extension exactly once.

## 2. Deploy on Streamlit Community Cloud

1. Open Streamlit Community Cloud and connect your GitHub account.
2. Select this repository: manasa1134/AI-Enhanced-Retail-Sales-Profit-Analysis.
3. Select branch main and main file app.py.
4. Deploy the app.
5. For Gemini-powered features, open **App settings → Secrets** and add:

   ~~~toml
   GEMINI_API_KEY = "your-real-api-key"
   ~~~

6. Save secrets and reboot the app.

The dashboard, analytics tabs and report exports do not require a Gemini key. Only Gemini Business Insights and the AI Data Analyst chatbot need it.

## 3. Run locally

~~~bash
pip install -r requirements.txt
streamlit run app.py
~~~

For local Gemini use, set GEMINI_API_KEY as an environment variable or create a private .streamlit/secrets.toml file. Do not commit real secrets.

## 4. Common deployment checks

- Confirm data/retail_sales.xlsx exists and is spelled exactly as shown.
- Confirm the workbook sheet is named Cleaned_Data.
- Check that all required packages in requirements.txt finish installing.
- Check Streamlit logs if the app reports a missing column or sheet.
- Confirm the Gemini key is valid if AI features fail. Never paste the key into source code or GitHub.

## 5. Privacy

The workbook may contain customer names. Use an anonymized dataset before publishing or sharing the app publicly if the data is personal or confidential. Gemini receives aggregated metrics only; raw customer/order rows are not sent to the AI service.
