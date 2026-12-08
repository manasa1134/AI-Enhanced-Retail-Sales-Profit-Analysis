import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def _monthly_series(df):
    s = df.assign(Month=df["Order Date"].dt.to_period("M").dt.to_timestamp()).groupby("Month")["Sales"].sum().sort_index()
    return s.asfreq("MS", fill_value=0)

def _features(series):
    frame = pd.DataFrame({"y": series})
    frame["month"] = frame.index.month
    frame["year"] = frame.index.year
    frame["time"] = np.arange(len(frame))
    for lag in [1, 2, 3, 6, 12]:
        frame["lag_" + str(lag)] = frame["y"].shift(lag)
    return frame.dropna()

def forecast_next_months(df, periods=3):
    series = _monthly_series(df)
    data = _features(series)
    if len(data) < 18:
        raise ValueError("At least 30 months of monthly history are required for the 12-month lag features.")
    feature_cols = [c for c in data.columns if c != "y"]
    split = max(1, int(len(data) * 0.8))
    train, test = data.iloc[:split], data.iloc[split:]
    model = RandomForestRegressor(n_estimators=250, random_state=42, min_samples_leaf=2)
    model.fit(train[feature_cols], train["y"])
    if len(test):
        pred = model.predict(test[feature_cols])
        metrics = {"mae": float(mean_absolute_error(test["y"], pred)), "rmse": float(np.sqrt(mean_squared_error(test["y"], pred))), "r2": float(r2_score(test["y"], pred)) if len(test) > 1 else float("nan")}
    else:
        metrics = {"mae": float("nan"), "rmse": float("nan"), "r2": float("nan")}
    model.fit(data[feature_cols], data["y"])
    history = series.copy()
    rows = []
    for _ in range(periods):
        date = history.index[-1] + pd.offsets.MonthBegin(1)
        row = {"month": date.month, "year": date.year, "time": len(history)}
        for lag in [1, 2, 3, 6, 12]:
            row["lag_" + str(lag)] = float(history.iloc[-lag]) if len(history) >= lag else 0.0
        value = max(0.0, float(model.predict(pd.DataFrame([row])[feature_cols])[0]))
        rows.append({"Forecast Month": date.strftime("%b %Y"), "Predicted Sales": round(value, 2)})
        history.loc[date] = value
    return pd.DataFrame(rows), metrics
