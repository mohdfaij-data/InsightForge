"""Time-series forecasting with multiple model options.

Forecasting is refused (not fabricated) when no valid time dimension
or insufficient history exists.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd


@dataclass
class ForecastResult:
    available: bool
    reason: str = ""
    historical: pd.Series | None = None
    forecast: pd.Series | None = None
    lower_bound: pd.Series | None = None
    upper_bound: pd.Series | None = None
    model_used: str = ""
    mae: float | None = None
    rmse: float | None = None
    mape: float | None = None


def _prepare_series(df: pd.DataFrame, date_col: str, metric_col: str, freq: str = "ME") -> pd.Series | None:
    dts = pd.to_datetime(df[date_col], errors="coerce")
    tmp = df.assign(_d=dts).dropna(subset=["_d"])
    if len(tmp) < 4:
        return None
    series = tmp.set_index("_d")[metric_col].resample(freq).sum()
    return series


def _evaluate(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    mae = float(np.mean(np.abs(actual - predicted)))
    rmse = float(np.sqrt(np.mean((actual - predicted) ** 2)))
    nonzero = actual != 0
    mape = float(np.mean(np.abs((actual[nonzero] - predicted[nonzero]) / actual[nonzero])) * 100) if nonzero.any() else None
    return {"mae": mae, "rmse": rmse, "mape": mape}


def _moving_average_forecast(series: pd.Series, horizon: int, window: int = 3) -> tuple[pd.Series, pd.Series, pd.Series]:
    last_avg = series.tail(window).mean()
    std = series.tail(max(window, 4)).std() if len(series) > 1 else 0
    idx = pd.date_range(series.index[-1], periods=horizon + 1, freq="ME")[1:]
    forecast = pd.Series([last_avg] * horizon, index=idx)
    lower = forecast - 1.96 * (std or 0)
    upper = forecast + 1.96 * (std or 0)
    return forecast, lower, upper


def _exponential_smoothing_forecast(series: pd.Series, horizon: int) -> tuple[pd.Series, pd.Series, pd.Series]:
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    model = ExponentialSmoothing(series, trend="add", seasonal=None, initialization_method="estimated")
    fit = model.fit()
    forecast = fit.forecast(horizon)
    resid_std = np.std(fit.resid) if len(fit.resid) else 0
    lower = forecast - 1.96 * resid_std
    upper = forecast + 1.96 * resid_std
    return forecast, lower, upper


def _linear_trend_forecast(series: pd.Series, horizon: int) -> tuple[pd.Series, pd.Series, pd.Series]:
    x = np.arange(len(series))
    y = series.values.astype(float)
    coeffs = np.polyfit(x, y, 1)
    trend = np.poly1d(coeffs)
    future_x = np.arange(len(series), len(series) + horizon)
    idx = pd.date_range(series.index[-1], periods=horizon + 1, freq="ME")[1:]
    forecast_vals = trend(future_x)
    residuals = y - trend(x)
    std = residuals.std() if len(residuals) > 1 else 0
    forecast = pd.Series(forecast_vals, index=idx)
    lower = forecast - 1.96 * std
    upper = forecast + 1.96 * std
    return forecast, lower, upper


MODELS = {
    "Moving Average": _moving_average_forecast,
    "Exponential Smoothing": _exponential_smoothing_forecast,
    "Linear Trend": _linear_trend_forecast,
}


def run_forecast(
    df: pd.DataFrame,
    date_col: str | None,
    metric_col: str | None,
    horizon_months: int = 3,
    model: str = "Exponential Smoothing",
) -> ForecastResult:
    if not date_col or not metric_col:
        return ForecastResult(False, "A valid time dimension or metric was not detected.")

    series = _prepare_series(df, date_col, metric_col)
    if series is None or len(series) < 4:
        return ForecastResult(False, "Not enough historical periods to build a reliable forecast (need at least 4).")

    # Backtest on last 20% (min 1 point) for error metrics
    n_test = max(1, int(len(series) * 0.2))
    train, test = series.iloc[:-n_test], series.iloc[-n_test:]

    try:
        fn = MODELS.get(model, _linear_trend_forecast)
        if len(train) >= 4:
            bt_forecast, _, _ = fn(train, len(test))
            metrics = _evaluate(test.values.astype(float), bt_forecast.values[: len(test)].astype(float))
        else:
            metrics = {"mae": None, "rmse": None, "mape": None}

        forecast, lower, upper = fn(series, horizon_months)
    except Exception as e:
        # graceful fallback to linear trend if a model fails
        try:
            forecast, lower, upper = _linear_trend_forecast(series, horizon_months)
            metrics = {"mae": None, "rmse": None, "mape": None}
            model = "Linear Trend (fallback)"
        except Exception:
            return ForecastResult(False, f"Forecast could not be computed: {e}")

    return ForecastResult(
        available=True,
        historical=series,
        forecast=forecast,
        lower_bound=lower,
        upper_bound=upper,
        model_used=model,
        mae=metrics.get("mae"),
        rmse=metrics.get("rmse"),
        mape=metrics.get("mape"),
    )
