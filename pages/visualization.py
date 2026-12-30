"""Interactive Visualization Engine with chart validation and auto-recommendations."""
from __future__ import annotations

import streamlit as st

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import page_header
from ui.icons import span, md
from visualization.chart_engine import build_chart
from visualization.chart_validator import validate_chart_config, recommend_charts, CHART_REQUIREMENTS

st.set_page_config(page_title="Visualizations — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

df = state.filtered_df()
schema = state.schema

page_header("Visualizations", "visualize")
st.write("")

tab_auto, tab_custom = st.tabs([f"{md('sparkle')} Recommended Visualizations", f"{md('settings')} Custom Chart Builder"])

with tab_auto:
    recs = recommend_charts(schema)
    if not recs:
        st.info("Not enough detected structure (dates, metrics, categories) to auto-recommend charts. Try the Custom Chart Builder.", icon=md("info"))
    else:
        cols = st.columns(2)
        for i, rec in enumerate(recs):
            with cols[i % 2]:
                st.markdown(
                    f'<div style="display:flex; align-items:center; gap:8px; margin-bottom:4px;">'
                    f'{span(rec["icon"], 17, "var(--if-accent)")}<span style="font-weight:700;">{rec["title"]}</span></div>',
                    unsafe_allow_html=True,
                )
                validation = validate_chart_config(rec["chart_type"], schema, rec.get("x"), rec.get("y"))
                if validation.is_valid:
                    fig = build_chart(df, rec["chart_type"], x=rec.get("x"), y=rec.get("y"))
                    st.plotly_chart(fig, use_container_width=True, key=f"auto_chart_{i}")
                else:
                    st.warning(validation.message, icon=md("error"))

with tab_custom:
    chart_type = st.selectbox("Chart type", list(CHART_REQUIREMENTS.keys()))
    reqs = CHART_REQUIREMENTS.get(chart_type, {})

    col1, col2, col3, col4 = st.columns(4)
    x = col1.selectbox("X-axis", ["(none)"] + list(df.columns)) if "x" in reqs else None
    y = col2.selectbox("Y-axis (value)", ["(none)"] + list(df.columns)) if "y" in reqs else None
    color = col3.selectbox("Color / Group", ["(none)"] + list(df.columns))
    top_n = col4.number_input("Top N (0 = all)", min_value=0, max_value=100, value=0)

    x = None if x == "(none)" else x
    y = None if y == "(none)" else y
    color = None if color == "(none)" else color

    agg = st.selectbox("Aggregation", ["sum", "mean", "count", "min", "max", "median"])

    if chart_type == "Correlation Matrix":
        fig = build_chart(df, chart_type, title="Correlation Matrix")
        st.plotly_chart(fig, use_container_width=True)
    else:
        validation = validate_chart_config(chart_type, schema, x, y)
        if not validation.is_valid:
            st.warning(f"Invalid visualization\n\n{validation.message}", icon=md("error"))
            if validation.suggestion:
                st.info(validation.suggestion, icon=md("info"))
        else:
            try:
                fig = build_chart(
                    df, chart_type, x=x, y=y, color=color,
                    agg=agg, top_n=top_n or None, title=f"{y or ''} by {x or ''}".strip(),
                )
                st.plotly_chart(fig, use_container_width=True)
                st.download_button(
                    "Download chart data (CSV)",
                    data=df.to_csv(index=False).encode("utf-8"),
                    file_name="chart_data.csv",
                    icon=md("download"),
                )
            except Exception as e:
                st.error(f"Something went wrong while generating the visualization.\n\nPossible reason: {e}", icon=md("error"))
