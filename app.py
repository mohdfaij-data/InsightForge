"""InsightForge — AI-Powered Business Intelligence & Analytics Platform.

Main entry point / Home page. Premium white landing: one clear promise,
one-click sample data, and a guided path from upload to executive report.
"""
from __future__ import annotations

import streamlit as st

from core.configuration import APP_NAME, APP_TAGLINE
from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import kpi_card
from ui.icons import span, md
from data.profilers.quality_score import compute_quality_score
from sample_data.generator import SAMPLE_DATASETS

st.set_page_config(
    page_title=f"{APP_NAME} — {APP_TAGLINE}",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

render_sidebar_status()  # also applies the global theme


def _load_sample(name: str = "E-commerce Sales") -> None:
    df = SAMPLE_DATASETS[name]()
    DatasetManager.load_dataframe(df, f"{name} (Sample)")
    st.switch_page("pages/dashboard.py")


if not DatasetManager.has_dataset():
    # ---------------------------------------------------------- Hero
    st.markdown(
        f"""
        <div class="if-hero">
            <span class="if-badge if-badge-accent">{span("sparkle", 14)} AI-Powered Business Intelligence</span>
            <p class="if-hero-title">Turn raw data into<br><span class="if-grad">decisions that move.</span></p>
            <p class="if-hero-tagline">
                Upload a spreadsheet or connect a database — {APP_NAME} profiles, cleans and
                visualises it, then explains what changed, why it matters and what to do next.
                Every number is computed from your data, never guessed.
            </p>
            <div class="if-hero-stats">
                <span class="if-hero-stat"><b>15+</b>&nbsp; chart types, auto-recommended</span>
                <span class="if-hero-stat"><b>14</b>&nbsp; analysis workspaces</span>
                <span class="if-hero-stat"><b>4</b>&nbsp; one-click sample datasets</span>
                <span class="if-hero-stat"><b>PDF + HTML</b>&nbsp; executive reports</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Upload a Dataset", use_container_width=True, type="primary", icon=md("upload")):
            st.switch_page("pages/upload.py")
    with col2:
        if st.button("Try Sample Data (Instant)", use_container_width=True, icon=md("flask")):
            _load_sample()
    with col3:
        if st.button("Connect a Database", use_container_width=True, icon=md("database")):
            st.switch_page("pages/upload.py")
    st.caption("CSV · Excel · JSON · Parquet · TSV · ZIP · SQLite / PostgreSQL / MySQL — no setup, no code.")

    # ---------------------------------------------------------- How it works
    st.write("")
    st.markdown(
        f'<div class="if-section-eyebrow">{span("layers", 13, "var(--if-accent)")} How it works</div>',
        unsafe_allow_html=True,
    )
    st.markdown("#### From file to boardroom in three steps")
    st.write("")
    steps = [
        ("1", "Bring your data", "Drop a file, connect a database, or start with realistic sample data in one click."),
        ("2", "InsightForge does the heavy lifting", "Schema detection, quality scoring, no-code cleaning, KPIs, charts and grounded AI insights — automatically."),
        ("3", "Share the story", "Export a polished executive report as PDF or interactive HTML, plus cleaned data in CSV, Excel or JSON."),
    ]
    cols = st.columns(3)
    for col, (num, title, desc) in zip(cols, steps):
        with col:
            st.markdown(
                f"""
                <div class="if-feature-card">
                    <div class="if-step-num">{num}</div>
                    <div class="if-feature-title">{title}</div>
                    <div class="if-feature-desc">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # ---------------------------------------------------------- Capabilities
    st.write("")
    st.write("")
    st.markdown(
        f'<div class="if-section-eyebrow">{span("bolt", 13, "var(--if-accent)")} Capabilities</div>',
        unsafe_allow_html=True,
    )
    st.markdown("#### Everything an analyst does — in one workspace")
    st.write("")

    feature_cards = [
        ("cleaning", "Clean & Profile", "Automatic data-quality scoring, duplicate and missing-value repair, outlier handling — with undo."),
        ("visualize", "Visualize", "15+ smooth chart types with smart recommendations and invalid-configuration prevention."),
        ("ai_insights", "AI Insights", "Ranked, evidence-backed business insights — every figure grounded in your data."),
        ("chat", "Chat with Data", "Ask questions in plain English and get computed answers with evidence and charts."),
        ("forecasting", "Forecast", "Trend forecasting with confidence intervals and backtested accuracy (MAE, RMSE, MAPE)."),
        ("anomaly_nav", "Detect Anomalies", "IQR, Z-score, rolling statistics and Isolation Forest — with severity and explanation."),
        ("customers_nav", "Customer Analytics", "RFM segmentation into Champions, Loyal, At Risk and more, with next-step guidance."),
        ("reports", "Reports & PDF", "One-click executive reports — PDF for sharing, interactive HTML for exploring."),
    ]
    for row_start in (0, 4):
        cols = st.columns(4)
        for col, (icon_key, title, desc) in zip(cols, feature_cards[row_start:row_start + 4]):
            with col:
                st.markdown(
                    f"""
                    <div class="if-feature-card" style="min-height: 168px;">
                        <div class="if-feature-icon">{span(icon_key, 20, "var(--if-accent)")}</div>
                        <div class="if-feature-title">{title}</div>
                        <div class="if-feature-desc">{desc}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        st.write("")

else:
    # ---------------------------------------------------------- Returning user
    state = DatasetManager.get()
    quality = compute_quality_score(state.current_df, state.schema)

    st.markdown(
        f"""
        <div class="if-hero" style="padding: clamp(24px, 3.5vw, 40px);">
            <span class="if-badge if-badge-accent">{span("home", 14)} Welcome back</span>
            <p class="if-hero-title" style="font-size: clamp(1.9rem, 3.4vw, 2.6rem) !important;">{state.dataset_name}</p>
            <p class="if-hero-tagline">
                {state.metadata.get('rows', 0):,} rows · {state.metadata.get('columns', 0)} columns
                {f" · Detected domain: <b>{state.detected_domain.get('domain')}</b> ({state.detected_domain.get('confidence')}% confidence)" if state.detected_domain.get('confidence', 0) > 0 else ""}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Records", float(state.metadata.get("rows", 0)), "count")
    with c2:
        kpi_card("Data Quality", quality["overall_score"], "score_100")
    with c3:
        missing = int(state.current_df.isna().sum().sum())
        kpi_card("Missing Values", float(missing), "count")
    with c4:
        dupes = int(state.current_df.duplicated().sum())
        kpi_card("Duplicate Rows", float(dupes), "count")

    st.write("")
    st.markdown(
        f'<div class="if-section-eyebrow">{span("bolt", 13, "var(--if-accent)")} Quick Actions</div>',
        unsafe_allow_html=True,
    )
    st.write("")
    actions = [
        ("Dashboard", "dashboard", "pages/dashboard.py", True),
        ("Explore Data", "explorer", "pages/data_explorer.py", False),
        ("Clean Data", "cleaning", "pages/cleaning.py", False),
        ("Ask AI", "chat", "pages/chat.py", False),
        ("Insights", "ai_insights", "pages/insights.py", False),
        ("Export Report", "reports", "pages/reports.py", False),
    ]
    cols = st.columns(len(actions))
    for col, (label, icon_key, page, primary) in zip(cols, actions):
        with col:
            if st.button(label, use_container_width=True, icon=md(icon_key),
                         type="primary" if primary else "secondary"):
                st.switch_page(page)

st.write("")
st.divider()
st.markdown(
    f'<div class="if-footer">{APP_NAME} · {APP_TAGLINE} · Built by Mohd Faij &nbsp;·&nbsp; <a href="https://linkedin.com/in/mohdfaij-data" target="_blank" rel="noopener">LinkedIn</a> · <a href="https://github.com/mohdfaij-data" target="_blank" rel="noopener">GitHub</a> · <a href="https://vinfayz.xyz" target="_blank" rel="noopener">vinfayz.xyz</a></div>',
    unsafe_allow_html=True,
)
