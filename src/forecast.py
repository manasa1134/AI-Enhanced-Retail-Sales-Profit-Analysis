import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

FEATURES = ["month", "year", "lag_1", "lag_2", "lag_3", "rolling_3"]


def monthly_sales(df):
    data = df.copy()
    data["Order Date"] = pd.to_datetime(data["Order Date"], errors="coerce")
    data["Sales"] = pd.to_numeric(data["Sales"], errors="coerce")
    return (
        data.dropna(subset=["Order Date", "Sales"])
        .set_index("Order Date")["Sales"]
        .resample("MS").sum()
        .asfreq("MS", fill_value=0)
    )


def make_features(series):
    rows = []
    for i in range(3, len(series)):
        rows.append({
            "month": series.index[i].month,
            "year": series.index[i].year,
            "lag_1": series.iloc[i - 1],
            "lag_2": series.iloc[i - 2],
            "lag_3": series.iloc[i - 3],
            "rolling_3": series.iloc[i - 3:i].mean(),
            "target": series.iloc[i],
        })
    return pd.DataFrame(rows, index=series.index[3:])


def train_and_evaluate(df):
    """Evaluate chronologically, then refit on all history and forecast three months."""
    series = monthly_sales(df)
    feat = make_features(series)
    if len(feat) < 12:
        raise ValueError("At least 15 monthly observations are needed for this simple forecast.")

    test_n = min(6, max(3, len(feat) // 5))
    train, test = feat.iloc[:-test_n], feat.iloc[-test_n:]

    model = RandomForestRegressor(
        n_estimators=300, random_state=42, min_samples_leaf=2, n_jobs=-1
    )
    model.fit(train[FEATURES], train["target"])
    pred = model.predict(test[FEATURES])
    metrics = {
        "MAE": float(mean_absolute_error(test["target"], pred)),
        "RMSE": float(mean_squared_error(test["target"], pred) ** 0.5),
        "R2": float(r2_score(test["target"], pred)),
        "test_months": len(test),
    }

    final_model = RandomForestRegressor(
        n_estimators=300, random_state=42, min_samples_leaf=2, n_jobs=-1
    )
    final_model.fit(feat[FEATURES], feat["target"])

    history = series.copy()
    future = []
    for _ in range(3):
        next_date = history.index[-1] + pd.offsets.MonthBegin(1)
        row = pd.DataFrame([{
            "month": next_date.month,
            "year": next_date.year,
            "lag_1": history.iloc[-1],
            "lag_2": history.iloc[-2],
            "lag_3": history.iloc[-3],
            "rolling_3": history.iloc[-3:].mean(),
        }])
        value = float(final_model.predict(row[FEATURES])[0])
        future.append({
            "Month": next_date.strftime("%b %Y"),
            "Predicted Sales": value,
        })
        history.loc[next_date] = value

    return final_model, metrics, pd.DataFrame(future)
