# Model Notes

- Algorithm: RandomForestRegressor.
- Target: monthly total Sales.
- Features: calendar month, year, previous 1/2/3 months of sales, and previous 3-month average.
- Validation: chronological holdout using the final six monthly observations.
- Dataset history used for the recorded evaluation: 48 months (2009–2012).
- This is a small-data educational baseline. The R² score is modest; do not describe the forecast as highly accurate or production-ready.
