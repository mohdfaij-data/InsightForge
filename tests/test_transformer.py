import pandas as pd

from data.transformers import transformer


def test_create_calculated_column(sales_df):
    result, log, error = transformer.create_calculated_column(sales_df, "Margin", "Profit / Revenue * 100")
    assert error is None
    assert "Margin" in result.columns


def test_create_calculated_column_invalid_formula(sales_df):
    result, log, error = transformer.create_calculated_column(sales_df, "Bad", "NonExistentCol * 2")
    assert error is not None


def test_create_calculated_column_division_by_zero():
    df = pd.DataFrame({"A": [1, 2, 3], "B": [0, 0, 1]})
    result, log, error = transformer.create_calculated_column(df, "C", "A / B")
    assert error is None
    assert pd.isna(result["C"].iloc[0])


def test_conditional_column(sales_df):
    result, log, error = transformer.conditional_column(sales_df, "Profitable", "Profit > 300", "Yes", "No")
    assert error is None
    assert set(result["Profitable"].unique()).issubset({"Yes", "No"})


def test_group_and_aggregate(sales_df):
    result = transformer.group_and_aggregate(sales_df, ["Region"], {"Revenue": "sum"})
    assert len(result) == 4


def test_rename_columns(sales_df):
    result, log = transformer.rename_columns(sales_df, {"Revenue": "Sales"})
    assert "Sales" in result.columns
    assert "Revenue" not in result.columns


def test_drop_columns(sales_df):
    result, log = transformer.drop_columns(sales_df, ["Profit"])
    assert "Profit" not in result.columns


def test_bin_column(sales_df):
    result, log = transformer.bin_column(sales_df, "Revenue", 4)
    assert "Revenue_bin" in result.columns


def test_validate_formula_disallowed_chars(sales_df):
    ok, msg = transformer.validate_formula("import os; os.system('ls')", sales_df)
    assert not ok
