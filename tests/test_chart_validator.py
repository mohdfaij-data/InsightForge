from core.schema_detector import detect_schema
from visualization.chart_validator import validate_chart_config, recommend_charts


def test_valid_bar_chart(sales_df):
    schema = detect_schema(sales_df)
    result = validate_chart_config("Bar", schema, x="Region", y="Revenue")
    assert result.is_valid


def test_invalid_bar_chart_wrong_axes(sales_df):
    schema = detect_schema(sales_df)
    # X should be categorical, Y numeric -- reversed here
    result = validate_chart_config("Bar", schema, x="Revenue", y="Region")
    assert not result.is_valid
    assert result.suggestion or result.message


def test_scatter_requires_numeric_both_axes(sales_df):
    schema = detect_schema(sales_df)
    result = validate_chart_config("Scatter", schema, x="Region", y="Revenue")
    assert not result.is_valid


def test_missing_axis():
    schema = {"A": {"kind": "numeric"}}
    result = validate_chart_config("Bar", schema, x=None, y="A")
    assert not result.is_valid


def test_recommend_charts(sales_df):
    schema = detect_schema(sales_df)
    recs = recommend_charts(schema)
    assert len(recs) > 0
    for r in recs:
        assert "chart_type" in r
