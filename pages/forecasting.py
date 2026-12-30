"""Forecasting Engine page."""
from __future__ import annotations

import streamlit as st
import plotly.graph_objects as go

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import page_header
from ui.icons import span, md
from core.schema_detector import get_columns_by_semantic
from forecasting.forecasting_engine import run_forecast, MODELS
from visualization.themes import PLOTLY_TEMPLATE, ACCENT_COLOR

st.set_page_config(page_title="Forecasting — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

df = state.filtered_df()
schema = state.schema

page_header("Forecasting", "forecasting")
st.write("")

date_cols = get_columns_by_semantic(schema, "date")
numeric_cols = state.numeric_columns()

if not date_cols:
    st.warning("**Forecasting unavailable**\n\nA valid time dimension was not detected in this dataset.")
    st.stop()

col1, col2, col3, col4 = st.columns(4)
date_col = col1.selectbox("Date column", date_cols)
metric_col = col2.selectbox("Metric to forecast", numeric_cols) if numeric_cols else None
model = col3.selectbox("Model", list(MODELS.keys()))
horizon_label = col4.selectbox("Forecast horizon", ["Next 3 months", "Next 6 months", "Next 12 months"])
horizon = {"Next 3 months": 3, "Next 6 months": 6, "Next 12 months": 12}[horizon_label]

if not metric_col:
    st.info("No numeric columns available to forecast.")
    st.stop()

result = run_forecast(df, date_col, metric_col, horizon, model)

if not result.available:
    st.warning(f"**Forecasting unavailable**\n\n{result.reason}")
    st.stop()

fig = go.Figure()
fig.add_trace(go.Scatter(x=result.historical.index, y=result.historical.values, name="Historical", line=dict(color=ACCENT_COLOR, width=2.6, shape="spline", smoothing=0.55)))
fig.add_trace(go.Scatter(x=result.forecast.index, y=result.forecast.values, name="Forecast", line=dict(color="#D97706", width=2.6, dash="dash", shape="spline", smoothing=0.55)))
if result.upper_bound is not None:
    fig.add_trace(go.Scatter(x=result.upper_bound.index, y=result.upper_bound.values, name="Upper bound", line=dict(width=0), showlegend=False))
    fig.add_trace(go.Scatter(
        x=result.lower_bound.index, y=result.lower_bound.values, name="Confidence interval",
        fill="tonexty", fillcolor="rgba(217,119,6,0.14)", line=dict(width=0),
    ))
fig.update_layout(template=PLOTLY_TEMPLATE, title=f"{metric_col} Forecast ({model})")
st.plotly_chart(fig, use_container_width=True)

st.markdown("#### Forecast Details")
cols = st.columns(4)
cols[0].metric("Model Used", result.model_used)
cols[1].metric("MAE", f"{result.mae:,.2f}" if result.mae is not None else "N/A")
cols[2].metric("RMSE", f"{result.rmse:,.2f}" if result.rmse is not None else "N/A")
cols[3].metric("MAPE", f"{result.mape:,.1f}%" if result.mape is not None else "N/A")

st.markdown("#### Forecast Table")
import pandas as pd
forecast_table = pd.DataFrame({
    "Period": result.forecast.index,
    "Forecast": result.forecast.values,
    "Lower Bound": result.lower_bound.values if result.lower_bound is not None else None,
    "Upper Bound": result.upper_bound.values if result.upper_bound is not None else None,
})
st.dataframe(forecast_table, use_container_width=True)

st.download_button(
    "Download forecast (CSV)",
    data=forecast_table.to_csv(index=False).encode("utf-8"),
    file_name="forecast.csv",
    icon=md("download"),
)
