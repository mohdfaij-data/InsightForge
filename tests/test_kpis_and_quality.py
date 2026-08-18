import pandas as pd

from analytics.kpis import compute_kpis
from data.profilers.quality_score import compute_quality_score
from core.schema_detector import detect_schema


def test_compute_kpis(sales_df):
    schema = detect_schema(sales_df)
    kpis = compute_kpis(sales_df, schema)
    names = {k["name"] for k in kpis}
    assert "Revenue" in names
    assert "Profit" in names
    assert "Profit Margin" in names


def test_compute_kpis_no_business_columns(one_column_df):
    schema = detect_schema(one_column_df)
    kpis = compute_kpis(one_column_df, schema)
    assert kpis == []  # no revenue/profit/customer columns -> no fabricated KPIs


def test_compute_kpis_ignores_text_column_matching_semantic_name():
    """Regression test: a text column named 'Profit Notes' must not be
    treated as a numeric profit metric just because its name matches the
    'profit' keyword — this previously crashed with a TypeError in .sum().
    """
    df = pd.DataFrame({
        "Order_ID": ["A", "B", "C"],
        "Revenue": [100.0, 200.0, 300.0],
        "Profit Notes": ["good quarter", "N/A", "review pricing"],
    })
    schema = detect_schema(df)
    assert schema["Profit Notes"]["kind"] != "numeric"
    kpis = compute_kpis(df, schema)  # must not raise
    names = {k["name"] for k in kpis}
    assert "Revenue" in names
    assert "Profit" not in names  # no numeric profit column exists


def test_quality_score_perfect_data(sales_df):
    schema = detect_schema(sales_df)
    result = compute_quality_score(sales_df, schema)
    assert result["overall_score"] > 80


def test_quality_score_all_null(all_null_df):
    schema = detect_schema(all_null_df)
    result = compute_quality_score(all_null_df, schema)
    assert result["dimensions"]["completeness"] == 0.0


def test_quality_score_empty_df(empty_df):
    schema = detect_schema(empty_df)
    result = compute_quality_score(empty_df, schema)
    assert result["overall_score"] >= 0


def test_quality_score_with_duplicates(duplicate_df):
    schema = detect_schema(duplicate_df)
    result = compute_quality_score(duplicate_df, schema)
    assert result["dimensions"]["uniqueness"] < 100
