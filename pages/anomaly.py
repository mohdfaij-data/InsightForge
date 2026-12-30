"""Anomaly Detection page."""
from __future__ import annotations

import streamlit as st
import plotly.graph_objects as go

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import page_header
from ui.icons import span, md
from core.schema_detector import get_columns_by_semantic
from anomaly.anomaly_engine import run_anomaly_detection, recommend_method
from visualization.themes import PLOTLY_TEMPLATE, ACCENT_COLOR

st.set_page_config(page_title="Anomaly Detection — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

df = state.filtered_df()
schema = state.schema
numeric_cols = state.numeric_columns()
date_cols = get_columns_by_semantic(schema, "date")

page_header("Anomaly Detection", "anomaly_nav")
st.write("")

if not numeric_cols:
    st.info("No numeric columns detected for anomaly detection.")
    st.stop()

col1, col2, col3 = st.columns(3)
metric_col = col1.selectbox("Metric", numeric_cols)
date_col = col2.selectbox("Date column (optional)", ["(none)"] + date_cols)
date_col = None if date_col == "(none)" else date_col

suggested = recommend_method(df, metric_col)
method = col3.selectbox("Method", ["IQR", "Z-Score", "Rolling Statistics", "Isolation Forest"], index=["IQR", "Z-Score", "Rolling Statistics", "Isolation Forest"].index(suggested))
st.caption(f"Suggested method based on dataset size: **{suggested}**")

anomalies = run_anomaly_detection(df, metric_col, date_col, method)

st.metric("Anomalies Detected", len(anomalies))

if anomalies:
    # visualize
    fig = go.Figure()
    x_axis = df[date_col] if date_col else df.index
    fig.add_trace(go.Scatter(x=x_axis, y=df[metric_col], mode="lines+markers", name=metric_col, line=dict(color=ACCENT_COLOR, width=2.4, shape="spline", smoothing=0.4)))
    anomaly_x = [a.date if date_col else a.index for a in anomalies]
    anomaly_y = [a.actual_value for a in anomalies]
    fig.add_trace(go.Scatter(x=anomaly_x, y=anomaly_y, mode="markers", name="Anomaly", marker=dict(color="#DC2626", size=11, symbol="x", line=dict(width=2, color="#DC2626"))))
    fig.update_layout(template=PLOTLY_TEMPLATE, title=f"{metric_col} with Detected Anomalies")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Anomaly Details")
    severity_filter = st.multiselect("Filter by severity", ["High", "Medium", "Low"], default=["High", "Medium", "Low"])
    for a in anomalies:
        if a.severity not in severity_filter:
            continue
        sev_color = {"High": "var(--if-danger)", "Medium": "var(--if-warning)", "Low": "var(--if-success)"}[a.severity]
        with st.container(border=True):
            st.markdown(
                f'<div style="display:flex; align-items:center; gap:8px;">'
                f'<span style="width:8px; height:8px; border-radius:50%; background:{sev_color}; display:inline-block;"></span>'
                f'<span style="font-weight:700;">{a.severity} Severity</span></div>',
                unsafe_allow_html=True,
            )
            cols = st.columns(4)
            if a.date:
                cols[0].metric("Date", a.date)
            cols[1].metric(metric_col, f"{a.actual_value:,.2f}")
            cols[2].metric("Expected Range", f"{a.expected_low:,.0f}–{a.expected_high:,.0f}")
            cols[3].metric("Deviation", f"{a.deviation_pct:+.1f}%")
else:
    st.info("No anomalies detected with the current method.")
