"""Professional data profiling: dataset overview + per-column statistics."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def dataset_overview(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> dict[str, Any]:
    numeric_cols = [c for c, s in schema.items() if s["kind"] == "numeric"]
    categorical_cols = [c for c, s in schema.items() if s["kind"] == "categorical"]
    date_cols = [c for c, s in schema.items() if s["kind"] == "date"]

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "memory_mb": round(df.memory_usage(deep=True).sum() / (1024 ** 2), 2),
        "numeric_columns": len(numeric_cols),
        "categorical_columns": len(categorical_cols),
        "date_columns": len(date_cols),
        "missing_values": int(df.isna().sum().sum()),
        "missing_pct": round(float(df.isna().sum().sum()) / max(df.size, 1) * 100, 2),
        "duplicate_rows": int(df.duplicated().sum()),
    }


def column_profile(df: pd.DataFrame, column: str, kind: str) -> dict[str, Any]:
    series = df[column]
    n = len(series)
    non_null = series.dropna()

    base = {
        "column": column,
        "dtype": str(series.dtype),
        "kind": kind,
        "unique_count": int(series.nunique(dropna=True)),
        "null_count": int(series.isna().sum()),
        "null_pct": round(float(series.isna().mean()) * 100, 2) if n else 0.0,
        "cardinality_pct": round(float(series.nunique(dropna=True)) / n * 100, 2) if n else 0.0,
    }

    if kind == "numeric" and len(non_null) > 0:
        base.update({
            "min": float(non_null.min()),
            "max": float(non_null.max()),
            "mean": float(non_null.mean()),
            "median": float(non_null.median()),
            "std": float(non_null.std()) if len(non_null) > 1 else 0.0,
            "q1": float(non_null.quantile(0.25)),
            "q3": float(non_null.quantile(0.75)),
        })
    elif kind == "categorical" and len(non_null) > 0:
        top = non_null.value_counts().head(10)
        base["top_categories"] = [
            {"value": str(idx), "count": int(cnt), "pct": round(float(cnt) / len(non_null) * 100, 2)}
            for idx, cnt in top.items()
        ]
        mode = non_null.mode()
        base["most_frequent"] = str(mode.iloc[0]) if len(mode) else None
    elif kind == "date" and len(non_null) > 0:
        try:
            parsed = pd.to_datetime(non_null, errors="coerce", format="mixed")
        except Exception:
            parsed = pd.to_datetime(non_null, errors="coerce")
        parsed = parsed.dropna()
        if len(parsed):
            base.update({
                "min_date": str(parsed.min().date()),
                "max_date": str(parsed.max().date()),
                "range_days": int((parsed.max() - parsed.min()).days),
                "invalid_dates": int(len(non_null) - len(parsed)),
            })

    return base


def full_profile(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> dict[str, Any]:
    return {
        "overview": dataset_overview(df, schema),
        "columns": {
            col: column_profile(df, col, info["kind"])
            for col, info in schema.items()
        },
    }
