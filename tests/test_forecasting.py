import pandas as pd
import numpy as np

from forecasting.forecasting_engine import run_forecast


def test_forecast_unavailable_no_date_column(sales_df):
    result = run_forecast(sales_df, None, "Revenue")
    assert not result.available


def test_forecast_unavailable_insufficient_data():
    df = pd.DataFrame({"D": pd.date_range("2024-01-01", periods=2), "V": [1, 2]})
    result = run_forecast(df, "D", "V")
    assert not result.available


def test_forecast_available_with_enough_data():
    dates = pd.date_range("2023-01-01", periods=24, freq="ME")
    values = np.linspace(1000, 3000, 24) + np.random.default_rng(1).normal(0, 50, 24)
    df = pd.DataFrame({"D": dates, "V": values})
    result = run_forecast(df, "D", "V", horizon_months=3, model="Linear Trend")
    assert result.available
    assert len(result.forecast) == 3


def test_forecast_moving_average_model():
    dates = pd.date_range("2023-01-01", periods=12, freq="ME")
    values = [100] * 12
    df = pd.DataFrame({"D": dates, "V": values})
    result = run_forecast(df, "D", "V", horizon_months=3, model="Moving Average")
    assert result.available
    assert all(abs(v - 100) < 1e-6 for v in result.forecast.values)
