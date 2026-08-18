"""Statistical analysis: descriptive stats, correlations, distribution shape."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy import stats as scipy_stats


def descriptive_stats(df: pd.DataFrame, column: str) -> dict[str, Any]:
    s = df[column].dropna().astype(float)
    if len(s) == 0:
        return {}
    return {
        "count": int(len(s)),
        "mean": float(s.mean()),
        "median": float(s.median()),
        "std": float(s.std()) if len(s) > 1 else 0.0,
        "variance": float(s.var()) if len(s) > 1 else 0.0,
        "min": float(s.min()),
        "max": float(s.max()),
        "p25": float(s.quantile(0.25)),
        "p75": float(s.quantile(0.75)),
        "skewness": float(scipy_stats.skew(s)) if len(s) > 2 else 0.0,
        "kurtosis": float(scipy_stats.kurtosis(s)) if len(s) > 2 else 0.0,
    }


def correlation_matrix(df: pd.DataFrame, columns: list[str], method: str = "pearson") -> pd.DataFrame:
    numeric_df = df[columns].apply(pd.to_numeric, errors="coerce")
    return numeric_df.corr(method=method)


def interpret_correlation(r: float) -> str:
    magnitude = abs(r)
    direction = "positive" if r > 0 else "negative" if r < 0 else "no"
    if magnitude >= 0.7:
        strength = "strong"
    elif magnitude >= 0.4:
        strength = "moderate"
    elif magnitude >= 0.2:
        strength = "weak"
    else:
        strength = "very weak / negligible"
    return f"{strength} {direction} relationship" if r != 0 else "no relationship"


def top_correlated_pairs(df: pd.DataFrame, columns: list[str], top_n: int = 5) -> list[dict[str, Any]]:
    if len(columns) < 2:
        return []
    corr = correlation_matrix(df, columns)
    pairs = []
    seen = set()
    for c1 in columns:
        for c2 in columns:
            if c1 == c2 or (c2, c1) in seen:
                continue
            seen.add((c1, c2))
            val = corr.loc[c1, c2]
            if pd.isna(val):
                continue
            pairs.append({"col1": c1, "col2": c2, "r": float(val), "interpretation": interpret_correlation(val)})
    pairs.sort(key=lambda p: abs(p["r"]), reverse=True)
    return pairs[:top_n]
