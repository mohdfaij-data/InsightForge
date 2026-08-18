"""Multi-method anomaly detection with explainable severity levels."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd


@dataclass
class Anomaly:
    index: Any
    date: str | None
    metric: str
    actual_value: float
    expected_low: float
    expected_high: float
    deviation_pct: float
    severity: str  # High / Medium / Low
    method: str


def _severity(deviation_pct: float) -> str:
    d = abs(deviation_pct)
    if d >= 50:
        return "High"
    if d >= 20:
        return "Medium"
    return "Low"


def detect_iqr(series: pd.Series) -> tuple[pd.Series, float, float]:
    s = series.dropna()
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    mask = (series < lo) | (series > hi)
    return mask, float(lo), float(hi)


def detect_zscore(series: pd.Series, threshold: float = 3.0) -> tuple[pd.Series, float, float]:
    mean, std = series.mean(), series.std()
    if std == 0 or pd.isna(std):
        return pd.Series([False] * len(series), index=series.index), float(mean), float(mean)
    lo, hi = mean - threshold * std, mean + threshold * std
    mask = (series < lo) | (series > hi)
    return mask, float(lo), float(hi)


def detect_rolling(series: pd.Series, window: int = 3, threshold: float = 2.0) -> tuple[pd.Series, pd.Series, pd.Series]:
    rolling_mean = series.rolling(window, min_periods=1).mean()
    rolling_std = series.rolling(window, min_periods=1).std().fillna(0)
    lo = rolling_mean - threshold * rolling_std
    hi = rolling_mean + threshold * rolling_std
    mask = (series < lo) | (series > hi)
    return mask, lo, hi


def detect_isolation_forest(df: pd.DataFrame, columns: list[str]) -> pd.Series:
    from sklearn.ensemble import IsolationForest
    X = df[columns].dropna()
    if len(X) < 10:
        return pd.Series([False] * len(df), index=df.index)
    model = IsolationForest(contamination="auto", random_state=42)
    preds = model.fit_predict(X)
    mask = pd.Series(False, index=df.index)
    mask.loc[X.index] = preds == -1
    return mask


def run_anomaly_detection(
    df: pd.DataFrame,
    metric_col: str,
    date_col: str | None = None,
    method: str = "IQR",
) -> list[Anomaly]:
    if metric_col not in df.columns:
        return []
    series = df[metric_col]

    if method == "IQR":
        mask, lo, hi = detect_iqr(series)
        results = []
        for idx in series[mask].index:
            val = float(series.loc[idx])
            dev = ((val - hi) / hi * 100) if val > hi and hi else ((val - lo) / lo * 100) if lo else 0
            results.append(Anomaly(
                index=idx,
                date=str(df.loc[idx, date_col]) if date_col and date_col in df.columns else None,
                metric=metric_col,
                actual_value=val,
                expected_low=lo,
                expected_high=hi,
                deviation_pct=round(dev, 1),
                severity=_severity(dev),
                method="IQR",
            ))
        return sorted(results, key=lambda a: abs(a.deviation_pct), reverse=True)

    if method == "Z-Score":
        mask, lo, hi = detect_zscore(series)
        results = []
        for idx in series[mask].index:
            val = float(series.loc[idx])
            dev = ((val - hi) / hi * 100) if val > hi and hi else ((val - lo) / lo * 100) if lo else 0
            results.append(Anomaly(idx, str(df.loc[idx, date_col]) if date_col and date_col in df.columns else None,
                                    metric_col, val, lo, hi, round(dev, 1), _severity(dev), "Z-Score"))
        return sorted(results, key=lambda a: abs(a.deviation_pct), reverse=True)

    if method == "Rolling Statistics":
        mask, lo_s, hi_s = detect_rolling(series)
        results = []
        for idx in series[mask].index:
            val = float(series.loc[idx])
            lo, hi = float(lo_s.loc[idx]), float(hi_s.loc[idx])
            dev = ((val - hi) / hi * 100) if val > hi and hi else ((val - lo) / lo * 100) if lo else 0
            results.append(Anomaly(idx, str(df.loc[idx, date_col]) if date_col and date_col in df.columns else None,
                                    metric_col, val, lo, hi, round(dev, 1), _severity(dev), "Rolling Statistics"))
        return sorted(results, key=lambda a: abs(a.deviation_pct), reverse=True)

    if method == "Isolation Forest":
        mask = detect_isolation_forest(df, [metric_col])
        results = []
        mean = float(series.mean())
        std = float(series.std()) if series.std() else 0
        for idx in series[mask].index:
            val = float(series.loc[idx])
            dev = ((val - mean) / mean * 100) if mean else 0
            results.append(Anomaly(idx, str(df.loc[idx, date_col]) if date_col and date_col in df.columns else None,
                                    metric_col, val, mean - std, mean + std, round(dev, 1), _severity(dev), "Isolation Forest"))
        return sorted(results, key=lambda a: abs(a.deviation_pct), reverse=True)

    return []


def recommend_method(df: pd.DataFrame, metric_col: str) -> str:
    """Pick a sensible default method based on data characteristics."""
    n = len(df[metric_col].dropna())
    if n < 20:
        return "IQR"
    if n >= 100:
        return "Isolation Forest"
    return "Z-Score"
