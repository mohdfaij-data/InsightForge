import pandas as pd

from core.schema_detector import detect_schema, get_columns_by_semantic


def test_detect_schema_basic(sales_df):
    schema = detect_schema(sales_df)
    assert schema["Revenue"]["kind"] == "numeric"
    assert schema["Revenue"]["semantic"] == "revenue"
    assert schema["Region"]["kind"] == "categorical"
    assert schema["Order_Date"]["kind"] == "date"


def test_detect_schema_empty(empty_df):
    schema = detect_schema(empty_df)
    assert schema == {}


def test_detect_schema_all_null(all_null_df):
    schema = detect_schema(all_null_df)
    assert schema["A"]["null_pct"] == 100.0


def test_get_columns_by_semantic(sales_df):
    schema = detect_schema(sales_df)
    revenue_cols = get_columns_by_semantic(schema, "revenue")
    assert "Revenue" in revenue_cols


def test_identifier_detection(sales_df):
    schema = detect_schema(sales_df)
    assert schema["Order_ID"]["kind"] == "identifier"
