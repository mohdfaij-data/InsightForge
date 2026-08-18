import numpy as np
import pandas as pd

from data.cleaners import cleaner


def test_remove_duplicates(duplicate_df):
    result, log = cleaner.remove_duplicates(duplicate_df)
    assert len(result) == 3
    assert log["rows_affected"] == 2


def test_remove_duplicates_no_dupes(sales_df):
    result, log = cleaner.remove_duplicates(sales_df)
    assert log["rows_affected"] == 0


def test_handle_missing_mean():
    df = pd.DataFrame({"A": [1.0, 2.0, None, 4.0]})
    result, log = cleaner.handle_missing(df, "A", "mean")
    assert result["A"].isna().sum() == 0
    assert log["rows_affected"] == 1


def test_handle_missing_drop_rows():
    df = pd.DataFrame({"A": [1, None, 3]})
    result, log = cleaner.handle_missing(df, "A", "drop_rows")
    assert len(result) == 2


def test_handle_missing_all_null(all_null_df):
    result, log = cleaner.handle_missing(all_null_df, "A", "constant", constant_value=0)
    assert result["A"].isna().sum() == 0


def test_clean_text_operations():
    df = pd.DataFrame({"Name": ["  John  ", "MARY", "bob"]})
    result, log = cleaner.clean_text(df, "Name", ["trim", "titlecase"])
    assert result["Name"].iloc[0] == "John"


def test_clean_numeric_strings():
    df = pd.DataFrame({"Price": ["$1,200.50", "€300", "45%", None]})
    result, log = cleaner.clean_numeric_strings(df, "Price")
    assert result["Price"].iloc[0] == 1200.50
    assert result["Price"].iloc[2] == 0.45


def test_detect_outliers_iqr():
    s = pd.Series([1, 2, 3, 4, 5, 100])
    mask = cleaner.detect_outliers_iqr(s)
    assert mask.iloc[-1] == True


def test_detect_outliers_iqr_small_series():
    s = pd.Series([1, 2])
    mask = cleaner.detect_outliers_iqr(s)
    assert not mask.any()


def test_handle_outliers_zero_division_safe():
    # constant series -> std=0, should not raise
    s = pd.Series([5, 5, 5, 5, 5])
    mask = cleaner.detect_outliers_zscore(s)
    assert not mask.any()


def test_convert_to_date():
    df = pd.DataFrame({"D": ["2024-01-01", "not a date", "2024-03-01"]})
    result, log = cleaner.convert_to_date(df, "D")
    assert result["D"].isna().sum() == 1
