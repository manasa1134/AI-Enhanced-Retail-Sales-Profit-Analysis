from pathlib import Path
import pandas as pd

def load_data_with_quality(path: str | Path):
    """Load the workbook and return cleaned data plus transparent cleaning statistics."""
    raw = pd.read_excel(path, sheet_name="Cleaned_Data")
    raw.columns = [str(c).strip() for c in raw.columns]
    rows_before = int(len(raw))
    duplicate_rows = int(raw.duplicated().sum())
    missing_before = int(raw.isna().sum().sum())
    missing_by_column = raw.isna().sum()
    quality = {
        "Rows before cleaning": rows_before,
        "Duplicate rows removed": duplicate_rows,
        "Missing cells before cleaning": missing_before,
        "Rows removed for missing/invalid required fields": 0,
    }

    df = raw.copy()
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")
    for col in ["Sales", "Profit", "Discount", "Shipping Cost", "Order Quantity"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    invalid_required = int(df[["Order Date", "Sales", "Profit"]].isna().any(axis=1).sum())
    df = df.drop_duplicates().dropna(subset=["Order Date", "Sales", "Profit"])
    quality["Rows removed for missing/invalid required fields"] = invalid_required
    quality["Rows after cleaning"] = int(len(df))
    quality["Missing cells after cleaning"] = int(df.isna().sum().sum())
    quality["Columns with missing values after cleaning"] = int((df.isna().sum() > 0).sum())
    quality["Missing values by column"] = "; ".join(
        f"{name}: {int(count)}" for name, count in missing_by_column.items() if count > 0
    ) or "None detected"
    return df, quality


def load_data(path: str | Path) -> pd.DataFrame:
    """Backward-compatible cleaned-data loader."""
    df, _ = load_data_with_quality(path)
    return df

def filter_data(df, regions, categories, start, end):
    out = df[df["Region"].isin(regions) & df["Product Category"].isin(categories)].copy()
    return out[(out["Order Date"].dt.date >= start) & (out["Order Date"].dt.date <= end)]


def date_preset_range(df, preset):
    """Return (start, end) dates for a quick preset, relative to the latest order in the data."""
    first, last = df["Order Date"].min().date(), df["Order Date"].max().date()
    months = {"Last 12 months": 12, "Last 6 months": 6, "Last 3 months": 3}
    if preset in months:
        start = (pd.Timestamp(last) - pd.DateOffset(months=months[preset]) + pd.Timedelta(days=1)).date()
        return max(start, first), last
    if str(preset).isdigit():
        year = int(preset)
        return max(pd.Timestamp(year=year, month=1, day=1).date(), first), min(pd.Timestamp(year=year, month=12, day=31).date(), last)
    return first, last


def apply_filters(
    df,
    regions=None,
    categories=None,
    start=None,
    end=None,
    subcategories=None,
    segments=None,
    ship_modes=None,
    priorities=None,
    provinces=None,
    discount_range=None,
    profit_type="All",
    product_search="",
):
    """Apply every dashboard filter. A filter set to None is not applied."""
    out = df
    for column, values in (
        ("Region", regions),
        ("Product Category", categories),
        ("Product Sub-Category", subcategories),
        ("Customer Segment", segments),
        ("Ship Mode", ship_modes),
        ("Order Priority", priorities),
        ("Province", provinces),
    ):
        if values is not None and column in out.columns:
            out = out[out[column].isin(values)]
    if start is not None:
        out = out[out["Order Date"].dt.date >= start]
    if end is not None:
        out = out[out["Order Date"].dt.date <= end]
    if discount_range is not None:
        lo, hi = discount_range
        out = out[(out["Discount"] >= lo - 1e-9) & (out["Discount"] <= hi + 1e-9)]
    if profit_type == "Profitable only":
        out = out[out["Profit"] > 0]
    elif profit_type == "Loss-making only":
        out = out[out["Profit"] < 0]
    term = str(product_search or "").strip()
    if term:
        out = out[out["Product Name"].astype(str).str.contains(term, case=False, regex=False, na=False)]
    return out.copy()


def build_insights(df):
    insights = []
    region = df.groupby("Region")["Sales"].sum()
    category = df.groupby("Product Category")["Profit"].sum()
    product = df.groupby("Product Name")["Sales"].sum()
    segment = df.groupby("Customer Segment")["Profit"].sum()
    if not region.empty: insights.append("{} is the highest-sales region (sales: {:,.2f}).".format(region.idxmax(), region.max()))
    if not category.empty: insights.append("{} is the most profitable category (profit: {:,.2f}).".format(category.idxmax(), category.max()))
    if not product.empty: insights.append("Top revenue product: {} (sales: {:,.2f}).".format(product.idxmax(), product.max()))
    if not segment.empty: insights.append("{} contributes the highest segment profit ({:,.2f}).".format(segment.idxmax(), segment.max()))
    monthly = df.assign(Month=df["Order Date"].dt.to_period("M").dt.to_timestamp()).groupby("Month")["Sales"].sum().sort_index()
    if len(monthly) >= 2:
        delta = monthly.iloc[-1] - monthly.iloc[-2]
        direction = "increased" if delta >= 0 else "decreased"
        insights.append("Sales {} by {:,.2f} in the latest month versus the previous month.".format(direction, abs(delta)))
    loss_sales = df.loc[df["Profit"] < 0, "Sales"].sum()
    insights.append("Sales on loss-making rows total {:,.2f}; review discounting, costs and product mix.".format(loss_sales))
    return insights
