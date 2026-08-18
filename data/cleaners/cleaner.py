"""Data cleaning operations: duplicates, missing values, text, dates,
numerics, and outliers. Every function returns (new_df, summary_dict)
so callers can log the action and show a preview before applying.
"""
from __future__ import annotations

import re
from typing import Any

import numpy as np
import pandas as pd

from core.configuration import OUTLIER_IQR_MULTIPLIER


# ---------------------------------------------------------------- duplicates
def find_duplicates(df: pd.DataFrame, subset: list[str] | None = None) -> pd.DataFrame:
    return df[df.duplicated(subset=subset, keep=False)]


def remove_duplicates(df: pd.DataFrame, subset: list[str] | None = None, keep: str = "first") -> tuple[pd.DataFrame, dict]:
    before = len(df)
    result = df.drop_duplicates(subset=subset, keep=keep)
    removed = before - len(result)
    return result, {"action": "Remove duplicates", "rows_affected": removed, "details": f"Removed {removed} duplicate rows (keep={keep})"}


# ------------------------------------------------------------- missing values
def missing_value_summary(df: pd.DataFrame) -> pd.DataFrame:
    counts = df.isna().sum()
    pct = (counts / max(len(df), 1) * 100).round(2)
    out = pd.DataFrame({"column": counts.index, "missing_count": counts.values, "missing_pct": pct.values})
    return out[out["missing_count"] > 0].sort_values("missing_count", ascending=False).reset_index(drop=True)


def handle_missing(
    df: pd.DataFrame,
    column: str,
    strategy: str,
    constant_value: Any = None,
    group_by: str | None = None,
) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    affected = int(df[column].isna().sum())

    if strategy == "drop_rows":
        df = df.dropna(subset=[column])
    elif strategy == "drop_column":
        df = df.drop(columns=[column])
    elif strategy == "mean":
        df[column] = df[column].fillna(df[column].mean())
    elif strategy == "median":
        df[column] = df[column].fillna(df[column].median())
    elif strategy == "mode":
        mode = df[column].mode()
        if len(mode):
            df[column] = df[column].fillna(mode.iloc[0])
    elif strategy == "ffill":
        df[column] = df[column].ffill()
    elif strategy == "bfill":
        df[column] = df[column].bfill()
    elif strategy == "constant":
        df[column] = df[column].fillna(constant_value)
    elif strategy == "group_mean" and group_by:
        df[column] = df.groupby(group_by)[column].transform(lambda s: s.fillna(s.mean()))
    else:
        raise ValueError(f"Unknown missing-value strategy: {strategy}")

    return df, {
        "action": f"Fill missing values ({strategy})",
        "rows_affected": affected,
        "details": f"Applied '{strategy}' to {affected} missing values in '{column}'",
    }


# -------------------------------------------------------------- text cleaning
def clean_text(df: pd.DataFrame, column: str, operations: list[str]) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    s = df[column].astype(str)
    applied = []

    if "trim" in operations:
        s = s.str.strip()
        applied.append("trim whitespace")
    if "remove_extra_spaces" in operations:
        s = s.apply(lambda x: re.sub(r"\s+", " ", x))
        applied.append("remove extra spaces")
    if "lowercase" in operations:
        s = s.str.lower()
        applied.append("lowercase")
    if "uppercase" in operations:
        s = s.str.upper()
        applied.append("uppercase")
    if "titlecase" in operations:
        s = s.str.title()
        applied.append("title case")
    if "remove_special" in operations:
        s = s.apply(lambda x: re.sub(r"[^A-Za-z0-9\s]", "", x))
        applied.append("remove special characters")

    df[column] = s
    return df, {
        "action": "Text cleaning",
        "rows_affected": len(df),
        "details": f"Applied [{', '.join(applied)}] to '{column}'",
    }


def standardize_categories(df: pd.DataFrame, column: str, mapping: dict[str, str]) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    affected = df[column].isin(mapping.keys()).sum()
    df[column] = df[column].replace(mapping)
    return df, {
        "action": "Standardize categories",
        "rows_affected": int(affected),
        "details": f"Standardized {affected} values in '{column}'",
    }


# -------------------------------------------------------------- date cleaning
def convert_to_date(df: pd.DataFrame, column: str) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    before_valid = df[column].notna().sum()
    try:
        df[column] = pd.to_datetime(df[column], errors="coerce", format="mixed")
    except Exception:
        df[column] = pd.to_datetime(df[column], errors="coerce")
    after_valid = df[column].notna().sum()
    invalid = before_valid - after_valid
    return df, {
        "action": "Convert to date",
        "rows_affected": int(invalid),
        "details": f"Converted '{column}' to datetime ({invalid} values became invalid/NaT)",
    }


def extract_date_part(df: pd.DataFrame, column: str, part: str) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    if not pd.api.types.is_datetime64_any_dtype(df[column]):
        df[column] = pd.to_datetime(df[column], errors="coerce")
    new_col = f"{column}_{part}"
    if part == "year":
        df[new_col] = df[column].dt.year
    elif part == "month":
        df[new_col] = df[column].dt.month
    elif part == "quarter":
        df[new_col] = df[column].dt.quarter
    elif part == "weekday":
        df[new_col] = df[column].dt.day_name()
    else:
        raise ValueError(f"Unknown date part: {part}")
    return df, {
        "action": f"Extract {part}",
        "rows_affected": len(df),
        "details": f"Created '{new_col}' from '{column}'",
    }


# ----------------------------------------------------------- numeric cleaning
def clean_numeric_strings(df: pd.DataFrame, column: str) -> tuple[pd.DataFrame, dict]:
    """Strip currency symbols, thousands separators and % signs, then coerce to float."""
    df = df.copy()
    original_non_numeric = (~df[column].apply(lambda x: isinstance(x, (int, float, np.integer, np.floating)))).sum()

    def _clean(v):
        if pd.isna(v):
            return np.nan
        if isinstance(v, (int, float, np.integer, np.floating)):
            return float(v)
        s = str(v).strip()
        s = re.sub(r"[₹$€£,]", "", s)
        is_pct = s.endswith("%")
        s = s.rstrip("%").strip()
        try:
            val = float(s)
            return val / 100 if is_pct else val
        except ValueError:
            return np.nan

    df[column] = df[column].apply(_clean)
    return df, {
        "action": "Clean numeric strings",
        "rows_affected": int(original_non_numeric),
        "details": f"Parsed numeric values (currency/%% symbols) in '{column}'",
    }


# ---------------------------------------------------------------- outliers
def detect_outliers_iqr(series: pd.Series) -> pd.Series:
    s = series.dropna()
    if len(s) < 4:
        return pd.Series([False] * len(series), index=series.index)
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    lo, hi = q1 - OUTLIER_IQR_MULTIPLIER * iqr, q3 + OUTLIER_IQR_MULTIPLIER * iqr
    return (series < lo) | (series > hi)


def detect_outliers_zscore(series: pd.Series, threshold: float = 3.0) -> pd.Series:
    s = series.astype(float)
    mean, std = s.mean(), s.std()
    if std == 0 or pd.isna(std):
        return pd.Series([False] * len(series), index=series.index)
    z = (s - mean) / std
    return z.abs() > threshold


def detect_outliers_modified_zscore(series: pd.Series, threshold: float = 3.5) -> pd.Series:
    s = series.astype(float)
    median = s.median()
    mad = (s - median).abs().median()
    if mad == 0 or pd.isna(mad):
        return pd.Series([False] * len(series), index=series.index)
    modified_z = 0.6745 * (s - median) / mad
    return modified_z.abs() > threshold


OUTLIER_METHODS = {
    "IQR": detect_outliers_iqr,
    "Z-Score": detect_outliers_zscore,
    "Modified Z-Score": detect_outliers_modified_zscore,
}


def handle_outliers(df: pd.DataFrame, column: str, method: str, action: str) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    detector = OUTLIER_METHODS.get(method, detect_outliers_iqr)
    mask = detector(df[column])
    count = int(mask.sum())

    if action == "remove":
        df = df[~mask]
    elif action == "cap":
        s = df[column].dropna()
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        lo, hi = q1 - OUTLIER_IQR_MULTIPLIER * iqr, q3 + OUTLIER_IQR_MULTIPLIER * iqr
        df[column] = df[column].clip(lower=lo, upper=hi)
    elif action == "winsorize":
        lo_q, hi_q = df[column].quantile(0.05), df[column].quantile(0.95)
        df[column] = df[column].clip(lower=lo_q, upper=hi_q)
    # "keep" -> no-op, just reporting

    return df, {
        "action": f"Outlier handling ({method}, {action})",
        "rows_affected": count,
        "details": f"Detected {count} outliers in '{column}' using {method}; action='{action}'",
    }
