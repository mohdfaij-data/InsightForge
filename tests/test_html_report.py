import pandas as pd
import numpy as np

from core.schema_detector import detect_schema
from analytics.business_metrics import detect_domain
from reporting.html_report import build_executive_report_html


def test_report_generates_for_full_dataset(sales_df):
    schema = detect_schema(sales_df)
    domain = detect_domain(sales_df, schema)
    html = build_executive_report_html("Sales", sales_df, schema, domain)
    assert "<html" in html and "</html>" in html
    assert "plotly" in html.lower()
    assert "Executive KPIs" in html
    assert "AI Insights" in html
    assert "AI Recommendations" in html


def test_report_handles_no_date_column():
    df = pd.DataFrame({
        "Region": ["N", "S", "E", "W"] * 10,
        "Revenue": np.random.default_rng(1).uniform(100, 1000, 40),
        "Profit": np.random.default_rng(2).uniform(10, 100, 40),
    })
    schema = detect_schema(df)
    domain = detect_domain(df, schema)
    html = build_executive_report_html("No date", df, schema, domain)
    assert "<html" in html  # must not raise


def test_report_handles_mostly_categorical_dataset():
    df = pd.DataFrame({"A": ["x", "y", "z"] * 10, "B": ["p", "q"] * 15, "C": ["m", "n", "o"] * 10})
    schema = detect_schema(df)
    domain = detect_domain(df, schema)
    html = build_executive_report_html("Categorical only", df, schema, domain)
    assert "<html" in html
    assert "No standard business KPIs" in html or "Not enough data" in html


def test_report_handles_empty_dataframe(empty_df):
    schema = detect_schema(empty_df)
    domain = detect_domain(empty_df, schema)
    html = build_executive_report_html("Empty", empty_df, schema, domain)
    assert "<html" in html  # must not raise even on empty data


def test_report_respects_include_flags(sales_df):
    schema = detect_schema(sales_df)
    domain = detect_domain(sales_df, schema)
    html_without = build_executive_report_html(
        "Sales", sales_df, schema, domain, include_forecast=False, include_anomalies=False
    )
    assert "<h2>Forecast</h2>" not in html_without
