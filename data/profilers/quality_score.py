"""Deterministic data quality scoring — never fabricated.

Score is a weighted average of dimensions computed directly from the
dataframe: completeness, uniqueness, validity (type correctness) and
outlier level.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from core.configuration import OUTLIER_IQR_MULTIPLIER, HIGH_CARDINALITY_RATIO


def _completeness(df: pd.DataFrame) -> float:
    if df.size == 0:
        return 100.0
    return round(100 * (1 - df.isna().sum().sum() / df.size), 2)


def _uniqueness(df: pd.DataFrame) -> float:
    if len(df) == 0:
        return 100.0
    dup_ratio = df.duplicated().sum() / len(df)
    return round(100 * (1 - dup_ratio), 2)


def _validity(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> float:
    """Fraction of cells that match their detected type without coercion errors."""
    if df.size == 0:
        return 100.0
    problems = 0
    total = 0
    for col, info in schema.items():
        series = df[col].dropna()
        total += len(series)
        if info["kind"] == "numeric":
            problems += (~series.apply(lambda x: isinstance(x, (int, float, np.integer, np.floating)))).sum()
        elif info["kind"] == "date":
            try:
                parsed = pd.to_datetime(series, errors="coerce", format="mixed")
            except Exception:
                parsed = pd.to_datetime(series, errors="coerce")
            problems += parsed.isna().sum()
    if total == 0:
        return 100.0
    return round(100 * (1 - problems / total), 2)


def _outlier_level(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> tuple[float, float]:
    """Returns (score, pct_outlier_cells) using IQR method on numeric columns."""
    numeric_cols = [c for c, s in schema.items() if s["kind"] == "numeric"]
    if not numeric_cols:
        return 100.0, 0.0
    total_outliers = 0
    total_cells = 0
    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) < 4:
            continue
        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr = q3 - q1
        lo, hi = q1 - OUTLIER_IQR_MULTIPLIER * iqr, q3 + OUTLIER_IQR_MULTIPLIER * iqr
        outliers = ((series < lo) | (series > hi)).sum()
        total_outliers += outliers
        total_cells += len(series)
    pct = round(100 * total_outliers / total_cells, 2) if total_cells else 0.0
    score = max(0.0, 100 - pct * 2)  # each 1% of outliers costs 2 points
    return round(score, 2), pct


def compute_quality_score(df: pd.DataFrame, schema: dict[str, dict[str, Any]]) -> dict[str, Any]:
    completeness = _completeness(df)
    uniqueness = _uniqueness(df)
    validity = _validity(df, schema)
    outlier_score, outlier_pct = _outlier_level(df, schema)

    weights = {"completeness": 0.35, "uniqueness": 0.20, "validity": 0.25, "outliers": 0.20}
    overall = (
        completeness * weights["completeness"]
        + uniqueness * weights["uniqueness"]
        + validity * weights["validity"]
        + outlier_score * weights["outliers"]
    )

    high_card_cols = [
        c for c, s in schema.items()
        if s["kind"] == "categorical" and len(df) > 0
        and s["unique_count"] / max(len(df), 1) > HIGH_CARDINALITY_RATIO
    ]

    findings = []
    findings.append(("✓" if completeness >= 95 else "⚠", f"{completeness:.1f}% complete"))
    findings.append(("✓" if validity >= 95 else "⚠", f"{validity:.1f}% type-valid" if validity < 100 else "No critical type issues"))
    if high_card_cols:
        findings.append(("⚠", f"{len(high_card_cols)} column(s) contain high-cardinality values"))
    if outlier_pct > 0:
        findings.append(("⚠" if outlier_pct > 2 else "✓", f"{outlier_pct:.1f}% potential outliers"))
    dup_count = int(df.duplicated().sum())
    if dup_count > 0:
        findings.append(("⚠", f"{dup_count} duplicate row(s) detected"))

    return {
        "overall_score": round(overall, 1),
        "dimensions": {
            "completeness": completeness,
            "uniqueness": uniqueness,
            "validity": validity,
            "outlier_level": outlier_score,
        },
        "outlier_pct": outlier_pct,
        "high_cardinality_columns": high_card_cols,
        "findings": findings,
    }
