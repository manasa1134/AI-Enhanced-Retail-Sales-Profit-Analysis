"""Advanced retail analytics and report-export helpers."""
from io import BytesIO

import pandas as pd


def discount_profit_analysis(df):
    """Summarise sales and profit across discount bands."""
    work = df.copy()
    bins = [-0.001, 0, 0.05, 0.10, 0.15, 0.20, 0.30, 1.001]
    labels = ["No discount", "0-5%", "5-10%", "10-15%", "15-20%", "20-30%", "Above 30%"]
    work["Discount Band"] = pd.cut(
        work["Discount"].fillna(0).clip(lower=0, upper=1),
        bins=bins, labels=labels, include_lowest=True
    )
    result = work.groupby("Discount Band", observed=False).agg(
        Records=("Sales", "size"),
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Average_Discount=("Discount", "mean"),
    ).reset_index()
    result["Profit Margin %"] = (
        result["Profit"] / result["Sales"].where(result["Sales"] != 0) * 100
    ).fillna(0)
    return result


def monthly_growth_analysis(df):
    work = df.assign(Month=df["Order Date"].dt.to_period("M").dt.to_timestamp())
    result = work.groupby("Month").agg(
        Sales=("Sales", "sum"), Profit=("Profit", "sum")
    ).sort_index().reset_index()
    result["Sales Growth %"] = result["Sales"].pct_change() * 100
    result["Profit Growth %"] = result["Profit"].pct_change() * 100
    return result


def yearly_growth_analysis(df):
    work = df.assign(Year=df["Order Date"].dt.year)
    result = work.groupby("Year").agg(
        Sales=("Sales", "sum"), Profit=("Profit", "sum")
    ).sort_index().reset_index()
    result["Sales Growth %"] = result["Sales"].pct_change() * 100
    result["Profit Growth %"] = result["Profit"].pct_change() * 100
    return result


def customer_analysis(df):
    if "Customer Name" not in df.columns:
        return pd.DataFrame(), pd.DataFrame(), {"customers": 0, "repeat_customers": 0, "repeat_rate": 0.0}
    work = df.copy()
    work["Customer Name"] = work["Customer Name"].fillna("Unknown").astype(str)
    customers = work.groupby("Customer Name").agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Orders=("Order ID", "nunique"),
        Quantity=("Order Quantity", "sum"),
    ).reset_index()
    customers["Customer Type"] = customers["Orders"].apply(
        lambda n: "Repeat" if n > 1 else "One-time"
    )
    customers = customers.sort_values("Sales", ascending=False)
    counts = customers["Customer Type"].value_counts()
    total = int(len(customers))
    repeat = int((customers["Customer Type"] == "Repeat").sum())
    summary = {
        "customers": total,
        "repeat_customers": repeat,
        "one_time_customers": int((customers["Customer Type"] == "One-time").sum()),
        "repeat_rate": round(repeat / total * 100, 1) if total else 0.0,
        "repeat_customer_sales": round(float(customers.loc[customers["Customer Type"] == "Repeat", "Sales"].sum()), 2),
    }
    return customers, counts.rename_axis("Customer Type").reset_index(name="Customers"), summary


def product_profitability(df):
    result = df.groupby("Product Name").agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Orders=("Order ID", "nunique"),
        Quantity=("Order Quantity", "sum"),
    ).reset_index()
    result["Profit Margin %"] = (
        result["Profit"] / result["Sales"].where(result["Sales"] != 0) * 100
    ).fillna(0)
    return result.sort_values("Profit", ascending=False)


def build_excel_report(df, summary, quality, discount, products, customers):
    """Create a multi-sheet Excel workbook in memory."""
    output = BytesIO()
    kpis = pd.DataFrame([
        ("Records in filtered view", len(df)),
        ("Total sales", float(df["Sales"].sum())),
        ("Total profit", float(df["Profit"].sum())),
        ("Unique orders", int(df["Order ID"].nunique())),
        ("Average discount", float(df["Discount"].mean())),
        ("Total shipping cost", float(df["Shipping Cost"].sum())),
        ("Profit margin %", float(df["Profit"].sum() / df["Sales"].sum() * 100) if df["Sales"].sum() else 0),
    ], columns=["Metric", "Value"])
    quality_frame = pd.DataFrame([{"Metric": k, "Value": v} for k, v in quality.items()])
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        kpis.to_excel(writer, sheet_name="Executive Summary", index=False)
        quality_frame.to_excel(writer, sheet_name="Data Quality", index=False)
        discount.to_excel(writer, sheet_name="Discount Analysis", index=False)
        products.head(100).to_excel(writer, sheet_name="Product Profitability", index=False)
        if not customers.empty:
            customers.head(100).to_excel(writer, sheet_name="Customer Analysis", index=False)
        df.to_excel(writer, sheet_name="Filtered Data", index=False)
        for sheet in writer.book.worksheets:
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for column_cells in sheet.columns:
                letter = column_cells[0].column_letter
                width = min(max(max(len(str(c.value or "")) for c in column_cells) + 2, 12), 36)
                sheet.column_dimensions[letter].width = width
    output.seek(0)
    return output.getvalue()


def build_pdf_report(df, quality, discount, products, growth):
    """Create a compact PDF report in memory using ReportLab."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    )

    output = BytesIO()
    doc = SimpleDocTemplate(
        output, pagesize=A4, rightMargin=16 * mm, leftMargin=16 * mm,
        topMargin=15 * mm, bottomMargin=15 * mm
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle", parent=styles["Title"], alignment=TA_CENTER,
        textColor=colors.HexColor("#243b80"), fontSize=19, leading=23
    ))
    story = [
        Paragraph("Retail Sales &amp; Profit Analysis", styles["ReportTitle"]),
        Paragraph("Executive report generated from the currently filtered dashboard data.", styles["BodyText"]),
        Spacer(1, 8 * mm),
    ]
    sales = float(df["Sales"].sum())
    profit = float(df["Profit"].sum())
    kpi_rows = [
        ["Metric", "Value"],
        ["Total sales", f"{sales:,.2f}"],
        ["Total profit", f"{profit:,.2f}"],
        ["Profit margin", f"{(profit / sales * 100) if sales else 0:.2f}%"],
        ["Unique orders", f"{df['Order ID'].nunique():,}"],
        ["Average discount", f"{df['Discount'].mean():.2%}"],
        ["Records in filtered view", f"{len(df):,}"],
    ]
    story += [Paragraph("Executive Summary", styles["Heading2"]), _pdf_table(kpi_rows), Spacer(1, 5 * mm)]
    quality_rows = [["Data quality check", "Result"]] + [[str(k), str(v)] for k, v in quality.items()]
    story += [Paragraph("Data Quality", styles["Heading2"]), _pdf_table(quality_rows), Spacer(1, 5 * mm)]
    discount_rows = [["Discount band", "Sales", "Profit", "Margin %"]]
    for _, row in discount.iterrows():
        discount_rows.append([
            str(row["Discount Band"]), f"{row['Sales']:,.0f}",
            f"{row['Profit']:,.0f}", f"{row['Profit Margin %']:.1f}%"
        ])
    story += [Paragraph("Discount &amp; Profit Analysis", styles["Heading2"]), _pdf_table(discount_rows), Spacer(1, 5 * mm)]
    product_rows = [["Product", "Sales", "Profit", "Margin %"]]
    for _, row in products.head(10).iterrows():
        product_rows.append([
            str(row["Product Name"])[:42], f"{row['Sales']:,.0f}",
            f"{row['Profit']:,.0f}", f"{row['Profit Margin %']:.1f}%"
        ])
    story += [Paragraph("Top 10 Products by Profit", styles["Heading2"]), _pdf_table(product_rows)]
    if not growth.empty:
        story += [Spacer(1, 5 * mm), Paragraph("Recent Monthly Performance", styles["Heading2"])]
        recent = growth.tail(6)
        growth_rows = [["Month", "Sales", "Sales growth %"]]
        for _, row in recent.iterrows():
            growth_rows.append([
                row["Month"].strftime("%b %Y"), f"{row['Sales']:,.0f}",
                "-" if pd.isna(row["Sales Growth %"]) else f"{row['Sales Growth %']:.1f}%"
            ])
        story.append(_pdf_table(growth_rows))
    doc.build(story)
    output.seek(0)
    return output.getvalue()


def _pdf_table(rows):
    from reportlab.lib import colors
    from reportlab.platypus import Table, TableStyle

    table = Table(rows, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243b80")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#d7deea")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f6fb")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return table
