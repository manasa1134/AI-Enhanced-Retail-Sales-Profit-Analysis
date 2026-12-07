# Run and deploy the dashboard

## 1. Add the dataset
Upload the original workbook as `data/retail_sales.xlsx`. The app expects this exact path and filename.

## 2. Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## 3. Enable Gemini AI
Create your own API key in Google AI Studio. Do not share it in chat or commit it to GitHub.

For local use, set the environment variable `GEMINI_API_KEY`, or copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and replace the placeholder with your key. The real `secrets.toml` must remain private.

For Streamlit Community Cloud:
1. Import this GitHub repository in Streamlit Community Cloud.
2. Set the app's main file to `app.py`.
3. In the app settings, open **Secrets** and add:
   ```toml
   GEMINI_API_KEY = "your-real-key"
   ```
4. Deploy or reboot the app.

## Important
A working deployment requires the workbook and your private Gemini API key. These account-specific credentials cannot safely be created or guessed by a collaborator. Do not commit the workbook if it contains private customer information; use an anonymized version for a public portfolio.
