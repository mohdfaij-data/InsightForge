"""Generates realistic sample datasets so users can try InsightForge
immediately without uploading their own data.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _rng(seed: int = 42) -> np.random.Generator:
    return np.random.default_rng(seed)


def generate_ecommerce(n: int = 2000, seed: int = 42) -> pd.DataFrame:
    rng = _rng(seed)
    regions = ["North", "South", "East", "West", "Central"]
    categories = ["Electronics", "Furniture", "Apparel", "Groceries", "Sports", "Beauty"]
    products = {
        "Electronics": ["Laptop", "Headphones", "Smartphone", "Monitor"],
        "Furniture": ["Desk", "Chair", "Bookshelf", "Sofa"],
        "Apparel": ["T-Shirt", "Jeans", "Jacket", "Shoes"],
        "Groceries": ["Coffee", "Snacks", "Beverages", "Cereal"],
        "Sports": ["Yoga Mat", "Dumbbells", "Running Shoes", "Bicycle"],
        "Beauty": ["Shampoo", "Perfume", "Skincare Set", "Makeup Kit"],
    }
    dates = pd.date_range("2024-01-01", "2025-12-31", freq="D")

    rows = []
    n_customers = max(50, n // 8)
    customer_ids = [f"CUST-{i:04d}" for i in range(1, n_customers + 1)]

    for i in range(n):
        cat = rng.choice(categories)
        product = rng.choice(products[cat])
        region = rng.choice(regions)
        date = rng.choice(dates)
        qty = int(rng.integers(1, 8))
        unit_price = float(rng.uniform(15, 900))
        revenue = round(qty * unit_price, 2)
        cost_ratio = rng.uniform(0.45, 0.85)
        cost = round(revenue * cost_ratio, 2)
        profit = round(revenue - cost, 2)
        # inject a few spikes for anomaly detection demo
        if rng.random() < 0.01:
            revenue *= rng.uniform(3, 6)
            profit = round(revenue - cost, 2)

        rows.append({
            "Order_ID": f"ORD-{i+1:06d}",
            "Order_Date": pd.Timestamp(date),
            "Customer_ID": rng.choice(customer_ids),
            "Region": region,
            "Category": cat,
            "Product": product,
            "Quantity": qty,
            "Unit_Price": round(unit_price, 2),
            "Revenue": revenue,
            "Cost": cost,
            "Profit": profit,
        })

    df = pd.DataFrame(rows).sort_values("Order_Date").reset_index(drop=True)
    return df


def generate_hr_analytics(n: int = 500, seed: int = 7) -> pd.DataFrame:
    rng = _rng(seed)
    departments = ["Engineering", "Sales", "Marketing", "HR", "Finance", "Operations"]
    hire_dates = pd.date_range("2015-01-01", "2025-06-01", freq="D")

    rows = []
    for i in range(n):
        dept = rng.choice(departments)
        hire_date = rng.choice(hire_dates)
        salary = float(rng.normal(65000, 18000))
        salary = max(30000, salary)
        attrition = rng.choice(["Yes", "No"], p=[0.15, 0.85])
        age = int(rng.integers(22, 60))
        rows.append({
            "Employee_ID": f"EMP-{i+1:05d}",
            "Department": dept,
            "Hire_Date": pd.Timestamp(hire_date),
            "Age": age,
            "Salary": round(salary, 2),
            "Attrition": attrition,
        })
    return pd.DataFrame(rows)


def generate_customer_churn(n: int = 1000, seed: int = 11) -> pd.DataFrame:
    rng = _rng(seed)
    plans = ["Basic", "Standard", "Premium"]
    rows = []
    for i in range(n):
        tenure = int(rng.integers(1, 72))
        monthly_charge = float(rng.uniform(20, 150))
        churn_prob = 0.4 if tenure < 6 else 0.15 if tenure < 24 else 0.05
        churn = rng.choice(["Yes", "No"], p=[churn_prob, 1 - churn_prob])
        rows.append({
            "Customer_ID": f"CUST-{i+1:05d}",
            "Plan": rng.choice(plans),
            "Tenure_Months": tenure,
            "Monthly_Charge": round(monthly_charge, 2),
            "Total_Charges": round(monthly_charge * tenure, 2),
            "Churn": churn,
        })
    return pd.DataFrame(rows)


def generate_marketing_campaigns(n: int = 300, seed: int = 21) -> pd.DataFrame:
    rng = _rng(seed)
    channels = ["Email", "Social Media", "Search Ads", "Display", "Affiliate"]
    dates = pd.date_range("2024-06-01", "2025-12-31", freq="W")
    rows = []
    for i in range(n):
        channel = rng.choice(channels)
        date = rng.choice(dates)
        spend = float(rng.uniform(500, 15000))
        impressions = int(rng.integers(5000, 500000))
        clicks = int(impressions * rng.uniform(0.01, 0.08))
        conversions = int(clicks * rng.uniform(0.02, 0.15))
        revenue = round(conversions * rng.uniform(30, 300), 2)
        rows.append({
            "Campaign_ID": f"CMP-{i+1:04d}",
            "Date": pd.Timestamp(date),
            "Channel": channel,
            "Spend": round(spend, 2),
            "Impressions": impressions,
            "Clicks": clicks,
            "Conversions": conversions,
            "Revenue": revenue,
        })
    return pd.DataFrame(rows)


SAMPLE_DATASETS = {
    "E-commerce Sales": generate_ecommerce,
    "HR Analytics": generate_hr_analytics,
    "Customer Churn": generate_customer_churn,
    "Marketing Campaigns": generate_marketing_campaigns,
}
