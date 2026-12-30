import numpy as np
import pandas as pd

from core.schema_detector import detect_schema
from analytics.business_metrics import detect_domain
from reporting.pdf_report import build_executive_report_pdf


def test_pdf_report_generates_for_full_dataset(sales_df):
    schema = detect_schema(sales_df)
    domain = detect_domain(sales_df, schema)
    pdf = build_executive_report_pdf("Sales", sales_df, schema, domain)
    assert isinstance(pdf, bytes)
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 3000


def test_pdf_report_handles_minimal_dataset():
    df = pd.DataFrame({
        "Region": ["N", "S", "E", "W"] * 10,
        "Revenue": np.random.default_rng(1).uniform(100, 1000, 40),
    })
    schema = detect_schema(df)
    domain = detect_domain(df, schema)
    pdf = build_executive_report_pdf("Minimal — ₹ test", df, schema, domain)
    assert pdf.startswith(b"%PDF")  # must not raise on unicode names
