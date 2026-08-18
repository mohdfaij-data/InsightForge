"""InsightForge — AI-Powered Business Intelligence & Analytics Platform.

Main entry point / Home page.
"""
from __future__ import annotations

import streamlit as st

from core.configuration import APP_NAME, APP_TAGLINE
from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import kpi_card
from ui.icons import span, md
from data.profilers.quality_score import compute_quality_score

st.set_page_config(
    page_title=f"{APP_NAME} — {APP_TAGLINE}",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

render_sidebar_status()  # also applies the global theme

st.markdown(
    f"""
    <div style="padding: 10px 0 4px 0;">
        <span class="if-badge if-badge-accent">{span("sparkle", 14)} AI-Powered Business Intelligence</span>
    </div>
    <p class="if-hero-title">{APP_NAME}</p>
    <p class="if-hero-tagline">{APP_TAGLINE}</p>
    """,
    unsafe_allow_html=True,
)
st.write("")

if not DatasetManager.has_dataset():
    st.markdown("#### Start analyzing your data")
    st.caption("Upload a CSV, Excel or JSON file, connect your database, or try a sample dataset — no setup required.")
    st.write("")

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Upload a Dataset", use_container_width=True, type="primary", icon=md("upload")):
            st.switch_page("pages/upload.py")
    with col2:
        if st.button("Connect a Database", use_container_width=True, icon=md("database")):
            st.switch_page("pages/upload.py")
    with col3:
        if st.button("Try Sample Data", use_container_width=True, icon=md("flask")):
            st.switch_page("pages/upload.py")

    st.divider()
    st.markdown(f'<div class="if-section-eyebrow">{span("layers", 13, "var(--if-accent)")} Capabilities</div>', unsafe_allow_html=True)
    st.markdown("#### What InsightForge can do")
    st.write("")

    feature_cards = [
        ("cleaning", "Clean & Profile", "Automatic data quality scoring, cleaning, and no-code transformation."),
        ("visualize", "Visualize", "15+ chart types with auto-recommendations and invalid-config prevention."),
        ("ai_insights", "AI Insights", "Ranked, evidence-backed business insights — every number grounded in your data."),
        ("forecasting", "Predict", "Forecasting, anomaly detection, and RFM customer segmentation."),
    ]
    cols = st.columns(4)
    for col, (icon_key, title, desc) in zip(cols, feature_cards):
        with col:
            st.markdown(
                f"""
                <div class="if-kpi-card" style="min-height: 150px;">
                    <div style="width:34px; height:34px; border-radius:9px; background:var(--if-accent-soft);
                                display:flex; align-items:center; justify-content:center;">
                        {span(icon_key, 18, "var(--if-accent)")}
                    </div>
                    <div style="font-weight:700; margin-top:10px; color: var(--if-text);">{title}</div>
                    <div style="font-size:0.85rem; color: var(--if-text-faint); margin-top:6px; line-height:1.4;">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

else:
    state = DatasetManager.get()
    quality = compute_quality_score(state.current_df, state.schema)

    col1, col2 = st.columns([2.2, 1])
    with col1:
        st.markdown(f'<div class="if-section-eyebrow">{span("home", 13, "var(--if-accent)")} Welcome back</div>', unsafe_allow_html=True)
        st.markdown(f"#### {state.dataset_name}")
        st.caption(f"{state.metadata.get('rows', 0):,} rows · {state.metadata.get('columns', 0)} columns")
        domain = state.detected_domain
        if domain.get("confidence", 0) > 0:
            st.markdown(
                f'<span class="if-badge">{span("category", 13)} {domain.get("domain")} · {domain.get("confidence")}% confidence</span>',
                unsafe_allow_html=True,
            )
    with col2:
        kpi_card("Data Quality", quality["overall_score"], "score_100")

    st.write("")
    st.write("")
    st.markdown(f'<div class="if-section-eyebrow">{span("bolt", 13, "var(--if-accent)")} Quick Actions</div>', unsafe_allow_html=True)
    st.write("")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        if st.button("Explore Data", use_container_width=True, icon=md("explorer")):
            st.switch_page("pages/data_explorer.py")
    with c2:
        if st.button("Clean Data", use_container_width=True, icon=md("cleaning")):
            st.switch_page("pages/cleaning.py")
    with c3:
        if st.button("Dashboard", use_container_width=True, icon=md("dashboard")):
            st.switch_page("pages/dashboard.py")
    with c4:
        if st.button("Ask AI", use_container_width=True, icon=md("chat")):
            st.switch_page("pages/chat.py")
    with c5:
        if st.button("Insights", use_container_width=True, icon=md("ai_insights")):
            st.switch_page("pages/insights.py")

st.write("")
st.write("")
st.divider()
st.caption("InsightForge · AI-Powered Business Intelligence & Analytics Platform")
