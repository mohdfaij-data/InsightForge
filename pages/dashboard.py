"""Executive Dashboard — the analytical story: what happened, why, where,
what matters, and what to do next. Every section is dataset-aware and
never renders an empty chart; unavailable analyses show a clear reason.
"""
from __future__ import annotations

from datetime import datetime

import pandas as pd
import streamlit as st

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import kpi_card, chart_fallback, insight_mini_card, page_header
from ui.icons import span, md
from analytics.kpis import compute_kpis, kpi_sparkline_series
from analytics.chart_intelligence import build_dashboard_recommendations
from analytics.statistics import top_correlated_pairs
from visualization.chart_engine import build_chart
from visualization.chart_validator import validate_chart_config
from ai.insight_engine import generate_insights
from core.schema_detector import get_columns_by_semantic

st.set_page_config(page_title="Dashboard — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

schema = state.schema

# ============================================================ SECTION 1: HEADER
h1, h2 = st.columns([3, 1])
with h1:
    st.markdown(f'<div class="if-section-eyebrow">{span("dashboard", 13, "var(--if-accent)")} Workspace</div>', unsafe_allow_html=True)
    st.markdown("## Executive Dashboard")
    st.caption(
        f"{state.dataset_name} · {state.metadata.get('rows', 0):,} rows · "
        f"{state.metadata.get('columns', 0)} columns · Last updated {datetime.now().strftime('%H:%M')}"
    )
with h2:
    st.write("")
    b1, b2 = st.columns(2)
    with b1:
        if st.button("Refresh", use_container_width=True, icon=md("refresh")):
            st.rerun()
    with b2:
        if st.button("Export", use_container_width=True, icon=md("export")):
            st.switch_page("pages/reports.py")

# ============================================================ SECTION 2: FILTER BAR
date_cols = get_columns_by_semantic(schema, "date")
filterable_cats = [
    c for c, s in schema.items()
    if s["kind"] == "categorical" and 1 < s.get("unique_count", 0) <= 30
][:3]

if date_cols or filterable_cats:
    with st.container(border=True):
        n_slots = (1 if date_cols else 0) + len(filterable_cats) + 1
        filter_cols = st.columns(n_slots)
        idx = 0
        if date_cols:
            dcol = date_cols[0]
            parsed = pd.to_datetime(state.current_df[dcol], errors="coerce").dropna()
            if len(parsed) > 0:
                lo, hi = parsed.min().date(), parsed.max().date()
                with filter_cols[idx]:
                    date_range = st.date_input("Date Range", value=(lo, hi), min_value=lo, max_value=hi, key="dash_date_filter")
                if isinstance(date_range, tuple) and len(date_range) == 2:
                    state.filters[dcol] = {"type": "date_range", "min": date_range[0], "max": date_range[1]}
                idx += 1
        for cat in filterable_cats:
            with filter_cols[idx]:
                options = sorted(state.current_df[cat].dropna().unique().tolist())
                selected = st.multiselect(cat, options, default=[], key=f"dash_filter_{cat}")
                if selected:
                    state.filters[cat] = {"type": "categories", "values": selected}
                elif cat in state.filters:
                    del state.filters[cat]
            idx += 1
        with filter_cols[-1]:
            st.write("")
            if st.button("Clear Filters", use_container_width=True, icon=md("clear")):
                state.filters = {}
                st.rerun()

df = state.filtered_df()
if len(df) == 0:
    st.warning("Current filters return no rows. Adjust or clear filters above.")
    st.stop()

st.write("")

# ============================================================ SECTION 3: KPI GRID
kpis = compute_kpis(df, schema)
primary_date = date_cols[0] if date_cols else None

if kpis:
    cols = st.columns(min(len(kpis), 4))
    for i, kpi in enumerate(kpis[:4]):
        with cols[i % len(cols)]:
            metric_col_for_spark = kpi["name"] if kpi["name"] in df.columns else None
            spark_vals = kpi_sparkline_series(df, primary_date, metric_col_for_spark) if metric_col_for_spark else None
            kpi_card(kpi["name"], kpi["value"], kpi["format"], kpi.get("previous"), kpi.get("change_pct"), sparkline_values=spark_vals)
    if len(kpis) > 4:
        cols2 = st.columns(min(len(kpis) - 4, 4))
        for i, kpi in enumerate(kpis[4:8]):
            with cols2[i % len(cols2)]:
                kpi_card(kpi["name"], kpi["value"], kpi["format"], kpi.get("previous"), kpi.get("change_pct"))
else:
    chart_fallback("No standard business KPIs detected", "Revenue, profit, order, or customer columns were not found in this dataset. KPIs will appear automatically once compatible columns are present.")

st.write("")

# ============================================================ CHART INTELLIGENCE
recs = build_dashboard_recommendations(df, schema)


def render_chart(rec, height: int | None = None) -> bool:
    if rec is None:
        return False
    if rec.chart_type != "Correlation Matrix":
        validation = validate_chart_config(rec.chart_type, schema, rec.x, rec.y)
        if not validation.is_valid:
            return False
    try:
        fig = build_chart(df, rec.chart_type, x=rec.x, y=rec.y, color=rec.color, top_n=rec.top_n, title=rec.title)
        if height:
            fig.update_layout(height=height)
        st.markdown(f"**{rec.title}**")
        st.caption(rec.subtitle)
        st.plotly_chart(fig, use_container_width=True)
        return True
    except Exception:
        return False


# ============================================================ SECTION 4: MAIN CHART ROW (trend + breakdown)
st.markdown(f'<div class="if-section-eyebrow">{span("chart_line", 13, "var(--if-accent)")} Performance</div>', unsafe_allow_html=True)
c1, c2 = st.columns([1.4, 1])
with c1:
    with st.container(border=True):
        if not render_chart(recs["trend"], height=340):
            chart_fallback(
                "Not enough data for a time-series analysis",
                "A valid date column and a numeric business metric are required to chart a trend.",
            )
with c2:
    with st.container(border=True):
        if not render_chart(recs["breakdown"], height=340):
            chart_fallback(
                "Not enough data for a category breakdown",
                "A categorical dimension paired with a numeric metric is required.",
            )

st.write("")

# ============================================================ SECTION 5: DISTRIBUTION + RELATIONSHIP
c3, c4 = st.columns(2)
with c3:
    with st.container(border=True):
        if not render_chart(recs["distribution"], height=320):
            chart_fallback(
                "Not enough data for a distribution view",
                "A categorical dimension paired with a numeric metric is required.",
            )
with c4:
    with st.container(border=True):
        if not render_chart(recs["relationship"], height=320):
            chart_fallback(
                "Not enough data for a relationship analysis",
                "At least two numeric columns, or one numeric and one categorical column, are required.",
            )

st.write("")

# ============================================================ SECTION 6: DEEP ANALYSIS (Top-N)
st.markdown(f'<div class="if-section-eyebrow">{span("target", 13, "var(--if-accent)")} Deep Analysis</div>', unsafe_allow_html=True)
with st.container(border=True):
    if not render_chart(recs["topn"], height=380):
        chart_fallback(
            "Not enough data for a top-performer ranking",
            "A product/customer-style identifier paired with a numeric metric is required.",
        )

st.write("")

# ============================================================ SECTION 7: CORRELATION MATRIX
corr_rec = recs["correlation"]
if corr_rec is not None:
    st.markdown(f'<div class="if-section-eyebrow">{span("shuffle", 13, "var(--if-accent)")} Relationships Across Metrics</div>', unsafe_allow_html=True)
    with st.container(border=True):
        numeric_cols = [c for c, s in schema.items() if s["kind"] == "numeric"]
        render_chart(corr_rec, height=380)
        pairs = top_correlated_pairs(df, numeric_cols, top_n=1)
        if pairs:
            p = pairs[0]
            st.caption(f"Strongest relationship: **{p['col1']} ↔ {p['col2']}** · correlation {p['r']:.2f} ({p['interpretation']})")
    st.write("")

# ============================================================ SECTION 8: AI INSIGHTS
st.markdown(f'<div class="if-section-eyebrow">{span("sparkle", 13, "var(--if-accent)")} Intelligence</div>', unsafe_allow_html=True)
st.markdown("#### AI Insights")
insights = generate_insights(df, schema)[:4]
if insights:
    cols = st.columns(2)
    for i, ins in enumerate(insights):
        with cols[i % 2]:
            insight_mini_card(ins.icon, ins.category, ins.title, ins.narrative, ins.evidence, ins.confidence)
    if st.button("View all insights & recommendations", icon=md("arrow_right")):
        st.switch_page("pages/insights.py")
else:
    chart_fallback("Not enough signal for AI insights yet", "Try adding date, revenue, or category columns, or explore the Transformation page to create calculated metrics.")
