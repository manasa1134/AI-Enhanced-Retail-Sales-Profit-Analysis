import pandas as pd


def load_data(path="data/retail_sales.csv"):
    """Load the project dataset from a local CSV path."""
    return pd.read_csv(path, parse_dates=["Order Date", "Ship Date"])


def generate_business_insights(df):
    """Return simple, explainable business observations calculated from the data."""
    required = [
        "Sales", "Profit", "Region", "Product Category",
        "Product Name", "Customer Segment", "Order Date"
    ]
    missing = [column for column in required if column not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    rows = []
    region = df.groupby("Region", dropna=False)["Sales"].sum().sort_values(ascending=False)
    category = df.groupby("Product Category", dropna=False)["Profit"].sum().sort_values(ascending=False)
    product = df.groupby("Product Name", dropna=False)["Sales"].sum().sort_values(ascending=False)
    segment = df.groupby("Customer Segment", dropna=False)["Profit"].sum().sort_values(ascending=False)

    rows.append(f"Highest-sales region: {region.index[0]} (sales {region.iloc[0]:,.2f}).")
    rows.append(f"Most-profitable category: {category.index[0]} (profit {category.iloc[0]:,.2f}).")
    rows.append(f"Top product by revenue: {product.index[0]} (sales {product.iloc[0]:,.2f}).")
    rows.append(f"Highest-profit customer segment: {segment.index[0]} (profit {segment.iloc[0]:,.2f}).")

    dates = pd.to_datetime(df["Order Date"], errors="coerce")
    monthly = df.assign(_order_date=dates).dropna(subset=["_order_date"])
    monthly = monthly.groupby(monthly["_order_date"].dt.to_period("M"))["Sales"].sum().sort_index()
    if len(monthly) >= 2:
        change = monthly.iloc[-1] - monthly.iloc[-2]
        direction = "increased" if change >= 0 else "decreased"
        rows.append(
            f"Latest month sales {direction} by {abs(change):,.2f} "
            "compared with the previous month."
        )

    loss = df.loc[df["Profit"] < 0, "Sales"].sum()
    rows.append(
        f"Sales associated with loss-making rows: {loss:,.2f}; "
        "review discounts, shipping costs and product mix."
    )
    return rows
