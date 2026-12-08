import unittest
from datetime import datetime

import pandas as pd

from src.advanced_analytics import (
    discount_profit_analysis,
    monthly_growth_analysis,
    yearly_growth_analysis,
    customer_analysis,
    product_profitability,
    build_excel_report,
    build_pdf_report,
)


class AdvancedAnalyticsSmokeTests(unittest.TestCase):
    def setUp(self):
        self.data = pd.DataFrame({
            "Order Date": pd.to_datetime(["2024-01-05", "2024-01-20", "2024-02-03", "2024-02-18"]),
            "Order ID": ["O1", "O2", "O3", "O4"],
            "Customer Name": ["Asha", "Asha", "Ravi", "Mina"],
            "Product Name": ["Desk", "Chair", "Desk", "Lamp"],
            "Sales": [100.0, 80.0, 120.0, 50.0],
            "Profit": [20.0, -5.0, 30.0, 10.0],
            "Discount": [0.0, 0.05, 0.10, 0.20],
            "Shipping Cost": [4.0, 3.0, 5.0, 2.0],
            "Order Quantity": [1, 2, 1, 1],
        })

    def test_discount_growth_customer_and_product_metrics(self):
        discount = discount_profit_analysis(self.data)
        self.assertAlmostEqual(float(discount["Sales"].sum()), 350.0)
        growth = monthly_growth_analysis(self.data)
        self.assertEqual(len(growth), 2)
        yearly = yearly_growth_analysis(self.data)
        self.assertEqual(len(yearly), 1)
        customers, mix, summary = customer_analysis(self.data)
        self.assertEqual(summary["customers"], 3)
        self.assertEqual(summary["repeat_customers"], 1)
        self.assertEqual(int(mix["Customers"].sum()), 3)
        products = product_profitability(self.data)
        self.assertEqual(products.iloc[0]["Product Name"], "Desk")

    def test_excel_and_pdf_exports(self):
        discount = discount_profit_analysis(self.data)
        growth = monthly_growth_analysis(self.data)
        customers, _, _ = customer_analysis(self.data)
        products = product_profitability(self.data)
        quality = {"Rows before cleaning": 4, "Duplicate rows removed": 0}
        excel = build_excel_report(self.data, {}, quality, discount, products, customers)
        pdf = build_pdf_report(self.data, quality, discount, products, growth)
        self.assertTrue(excel.startswith(b"PK"))
        self.assertTrue(pdf.startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
