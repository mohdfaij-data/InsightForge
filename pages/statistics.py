"""Correlation & Statistics page."""
from __future__ import annotations

import streamlit as st
import plotly.express as px

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import page_header
from ui.icons import span, md
from analytics.statistics import descriptive_stats, correlation_matrix, top_correlated_pairs, interpret_correlation
from visualization.themes import PLOTLY_TEMPLATE

st.set_page_config(page_title="Statistics — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

df = state.filtered_df()
numeric_cols = state.numeric_columns()

page_header("Correlation & Statistics", "statistics")
st.write("")

if not numeric_cols:
    st.info("No numeric columns detected in this dataset.")
    st.stop()

tab_desc, tab_corr = st.tabs(["Descriptive Statistics", "Correlation Analysis"])

with tab_desc:
    col = st.selectbox("Column", numeric_cols)
    stats = descriptive_stats(df, col)
    if stats:
        cols = st.columns(4)
        cols[0].metric("Mean", f"{stats['mean']:,.2f}")
        cols[1].metric("Median", f"{stats['median']:,.2f}")
        cols[2].metric("Std Dev", f"{stats['std']:,.2f}")
        cols[3].metric("Variance", f"{stats['variance']:,.2f}")
        cols2 = st.columns(4)
        cols2[0].metric("Min", f"{stats['min']:,.2f}")
        cols2[1].metric("Max", f"{stats['max']:,.2f}")
        cols2[2].metric("P25", f"{stats['p25']:,.2f}")
        cols2[3].metric("P75", f"{stats['p75']:,.2f}")
        cols3 = st.columns(2)
        cols3[0].metric("Skewness", f"{stats['skewness']:,.2f}")
        cols3[1].metric("Kurtosis", f"{stats['kurtosis']:,.2f}")

        skew_note = "roughly symmetric" if abs(stats["skewness"]) < 0.5 else ("right-skewed (long tail of high values)" if stats["skewness"] > 0 else "left-skewed (long tail of low values)")
        st.caption(f"Distribution shape: {skew_note}.")

with tab_corr:
    if len(numeric_cols) < 2:
        st.info("Need at least two numeric columns for correlation analysis.")
    else:
        method = st.radio("Method", ["pearson", "spearman"], horizontal=True)
        corr = correlation_matrix(df, numeric_cols, method)
        fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1, template=PLOTLY_TEMPLATE)
        fig.update_layout(title="Correlation Matrix")
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("#### Key Relationships")
        pairs = top_correlated_pairs(df, numeric_cols, top_n=8)
        for p in pairs:
            st.write(f"**{p['col1']}** and **{p['col2']}** show a {p['interpretation']}. Correlation: {p['r']:.2f}")
