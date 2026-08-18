"""Data Profiling: dataset overview, per-column stats, data quality score."""
from __future__ import annotations

import streamlit as st
import plotly.express as px

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import page_header
from ui.icons import span, md
from ui.components import quality_dot
from data.profilers.profiler import full_profile
from data.profilers.quality_score import compute_quality_score
from visualization.themes import PLOTLY_TEMPLATE, ACCENT_COLOR

st.set_page_config(page_title="Data Profiling — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

df = state.current_df
schema = state.schema

page_header("Data Profiling", "profiling")
st.write("")

# ---- Data Quality Score -------------------------------------------------
quality = compute_quality_score(df, schema)
col1, col2 = st.columns([1, 3])
with col1:
    st.markdown("#### Data Quality Score")
    st.markdown(f"## {quality['overall_score']:.0f} / 100")
    st.progress(min(quality["overall_score"] / 100, 1.0))
with col2:
    st.markdown("#### Breakdown")
    dims = quality["dimensions"]
    dcols = st.columns(4)
    dcols[0].metric("Completeness", f"{dims['completeness']:.0f}%")
    dcols[1].metric("Uniqueness", f"{dims['uniqueness']:.0f}%")
    dcols[2].metric("Validity", f"{dims['validity']:.0f}%")
    dcols[3].metric("Outlier Level", f"{dims['outlier_level']:.0f}%")
    for symbol, text in quality["findings"]:
        icon_key = "check" if symbol == "✓" else "risk"
        color = "var(--if-success)" if symbol == "✓" else "var(--if-warning)"
        st.markdown(
            f'<div style="display:flex; align-items:center; gap:8px; margin:4px 0; color:var(--if-text-muted); font-size:0.9rem;">'
            f'{span(icon_key, 16, color)} {text}</div>',
            unsafe_allow_html=True,
        )

st.divider()

# ---- Dataset Overview -------------------------------------------------------
profile = full_profile(df, schema)
overview = profile["overview"]
st.markdown("#### Dataset Overview")
cols = st.columns(6)
cols[0].metric("Rows", f"{overview['rows']:,}")
cols[1].metric("Columns", overview["columns"])
cols[2].metric("Memory", f"{overview['memory_mb']} MB")
cols[3].metric("Missing Values", f"{overview['missing_values']:,}")
cols[4].metric("Missing %", f"{overview['missing_pct']}%")
cols[5].metric("Duplicate Rows", overview["duplicate_rows"])

st.divider()

# ---- Column-level profiling --------------------------------------------------
st.markdown("#### Column-level Profiling")
selected_col = st.selectbox("Select a column", list(df.columns))
col_info = profile["columns"][selected_col]
kind = col_info["kind"]

meta_cols = st.columns(4)
meta_cols[0].metric("Type", kind)
meta_cols[1].metric("Unique", col_info["unique_count"])
meta_cols[2].metric("Nulls", f"{col_info['null_count']} ({col_info['null_pct']}%)")
meta_cols[3].metric("Cardinality", f"{col_info['cardinality_pct']}%")

if kind == "numeric":
    stat_cols = st.columns(6)
    for i, key in enumerate(["min", "max", "mean", "median", "q1", "q3"]):
        if key in col_info:
            stat_cols[i].metric(key.upper(), f"{col_info[key]:,.2f}")
    if "std" in col_info:
        st.caption(f"Standard deviation: {col_info['std']:,.2f}")

    c1, c2 = st.columns(2)
    with c1:
        fig = px.histogram(df, x=selected_col, template=PLOTLY_TEMPLATE, color_discrete_sequence=[ACCENT_COLOR])
        fig.update_layout(title=f"Distribution of {selected_col}")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig2 = px.box(df, y=selected_col, template=PLOTLY_TEMPLATE, color_discrete_sequence=[ACCENT_COLOR])
        fig2.update_layout(title=f"Box Plot of {selected_col}")
        st.plotly_chart(fig2, use_container_width=True)

elif kind == "categorical":
    if "top_categories" in col_info:
        st.markdown(f"Most frequent value: **{col_info.get('most_frequent', 'N/A')}**")
        top_df = col_info["top_categories"]
        fig = px.bar(
            x=[t["value"] for t in top_df], y=[t["count"] for t in top_df],
            template=PLOTLY_TEMPLATE, color_discrete_sequence=[ACCENT_COLOR],
            labels={"x": selected_col, "y": "Count"},
        )
        fig.update_layout(title=f"Top categories in {selected_col}")
        st.plotly_chart(fig, use_container_width=True)

elif kind == "date":
    if "min_date" in col_info:
        dcols = st.columns(4)
        dcols[0].metric("Min Date", col_info["min_date"])
        dcols[1].metric("Max Date", col_info["max_date"])
        dcols[2].metric("Range (days)", col_info["range_days"])
        dcols[3].metric("Invalid Dates", col_info.get("invalid_dates", 0))
