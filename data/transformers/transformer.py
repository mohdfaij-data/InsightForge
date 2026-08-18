"""No-code transformation engine: rename, drop, calculated columns,
group by / aggregation, merge, pivot, sort, filter, binning.
"""
from __future__ import annotations

import re
from typing import Any

import numpy as np
import pandas as pd

_ALLOWED_FORMULA_CHARS = re.compile(r"^[A-Za-z0-9_ \.\+\-\*\/\(\)%,<>=!&|]+$")


def rename_columns(df: pd.DataFrame, mapping: dict[str, str]) -> tuple[pd.DataFrame, dict]:
    df = df.rename(columns=mapping)
    return df, {"action": "Rename columns", "details": f"Renamed: {mapping}", "rows_affected": None}


def drop_columns(df: pd.DataFrame, columns: list[str]) -> tuple[pd.DataFrame, dict]:
    df = df.drop(columns=[c for c in columns if c in df.columns])
    return df, {"action": "Drop columns", "details": f"Dropped: {columns}", "rows_affected": None}


def reorder_columns(df: pd.DataFrame, ordered_columns: list[str]) -> tuple[pd.DataFrame, dict]:
    remaining = [c for c in df.columns if c not in ordered_columns]
    df = df[[c for c in ordered_columns if c in df.columns] + remaining]
    return df, {"action": "Reorder columns", "details": "Columns reordered", "rows_affected": None}


def validate_formula(formula: str, df: pd.DataFrame) -> tuple[bool, str]:
    if not formula or not formula.strip():
        return False, "Formula is empty."
    if not _ALLOWED_FORMULA_CHARS.match(formula):
        return False, "Formula contains disallowed characters."
    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_ ]*", formula)
    referenced = {t.strip() for t in tokens if t.strip() in df.columns}
    if not referenced:
        return False, "Formula does not reference any existing column."
    return True, ""


def create_calculated_column(df: pd.DataFrame, new_column: str, formula: str) -> tuple[pd.DataFrame, dict, str | None]:
    """Safely evaluate a simple arithmetic formula referencing column names.

    Uses pandas.eval with a restricted local namespace (no builtins,
    no imports) rather than raw eval() on arbitrary user text.
    """
    ok, msg = validate_formula(formula, df)
    if not ok:
        return df, {"action": "Create column (failed)", "details": msg, "rows_affected": 0}, msg

    df = df.copy()
    # Build a safe namespace: only columns of df, division-by-zero -> NaN
    safe_formula = formula
    try:
        local_dict = {col: df[col] for col in df.columns if col in formula}
        # Guard divide-by-zero manually if a simple A/B pattern
        result = pd.eval(safe_formula, local_dict=local_dict, engine="python")
        result = pd.Series(result).replace([np.inf, -np.inf], np.nan)
        df[new_column] = result
        return df, {
            "action": "Create calculated column",
            "details": f"'{new_column}' = {formula}",
            "rows_affected": len(df),
        }, None
    except Exception as e:
        return df, {"action": "Create column (failed)", "details": str(e), "rows_affected": 0}, str(e)


def group_and_aggregate(df: pd.DataFrame, group_by: list[str], agg_map: dict[str, str]) -> pd.DataFrame:
    """agg_map: {column: 'sum'|'mean'|'count'|'min'|'max'|'median'}"""
    return df.groupby(group_by, dropna=False).agg(agg_map).reset_index()


def merge_datasets(left: pd.DataFrame, right: pd.DataFrame, on: list[str], how: str = "inner") -> pd.DataFrame:
    return left.merge(right, on=on, how=how)


def pivot_table(df: pd.DataFrame, index: list[str], columns: str, values: str, aggfunc: str = "sum") -> pd.DataFrame:
    return pd.pivot_table(df, index=index, columns=columns, values=values, aggfunc=aggfunc).reset_index()


def unpivot(df: pd.DataFrame, id_vars: list[str], value_vars: list[str]) -> pd.DataFrame:
    return df.melt(id_vars=id_vars, value_vars=value_vars, var_name="variable", value_name="value")


def sort_dataframe(df: pd.DataFrame, by: list[str], ascending: bool = True) -> pd.DataFrame:
    return df.sort_values(by=by, ascending=ascending)


def bin_column(df: pd.DataFrame, column: str, bins: int, labels: list[str] | None = None) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    new_col = f"{column}_bin"
    df[new_col] = pd.cut(df[column], bins=bins, labels=labels)
    return df, {"action": "Binning", "details": f"Created '{new_col}' with {bins} bins from '{column}'", "rows_affected": len(df)}


def conditional_column(df: pd.DataFrame, new_column: str, condition: str, true_value: Any, false_value: Any) -> tuple[pd.DataFrame, dict, str | None]:
    """condition: a boolean pandas.eval expression, e.g. "Profit > 0" """
    ok, msg = validate_formula(condition, df)
    if not ok:
        return df, {"action": "Conditional column (failed)", "details": msg, "rows_affected": 0}, msg
    df = df.copy()
    try:
        local_dict = {col: df[col] for col in df.columns if col in condition}
        mask = pd.eval(condition, local_dict=local_dict, engine="python")
        df[new_column] = np.where(mask, true_value, false_value)
        return df, {
            "action": "Create conditional column",
            "details": f"'{new_column}' = IF({condition}, {true_value}, {false_value})",
            "rows_affected": len(df),
        }, None
    except Exception as e:
        return df, {"action": "Conditional column (failed)", "details": str(e), "rows_affected": 0}, str(e)
