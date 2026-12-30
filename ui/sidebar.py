"""Sidebar branding, creator credit, grouped navigation, and dataset
status indicator — shown on every page. Streamlit's own auto-generated
page list is hidden (see ui/theme.py) in favor of this grouped,
icon-driven navigation.
"""
from __future__ import annotations

import streamlit as st

from core.dataset_manager import DatasetManager
from core.configuration import APP_NAME, APP_TAGLINE
from ui.theme import apply_theme
from ui.icons import span, md

CREATOR_NAME = "Mohd Faij"
CREATOR_INITIALS = "MF"

# (section label, [(page path, label, icon key), ...])
NAV_SECTIONS: list[tuple[str, list[tuple[str, str, str]]]] = [
    ("Workspace", [
        ("app.py", "Home", "home"),
        ("pages/dashboard.py", "Dashboard", "dashboard"),
    ]),
    ("Data", [
        ("pages/upload.py", "Upload Center", "upload"),
        ("pages/data_explorer.py", "Data Explorer", "explorer"),
        ("pages/profiling.py", "Profiling", "profiling"),
        ("pages/cleaning.py", "Cleaning", "cleaning"),
        ("pages/transformation.py", "Transformation", "transform"),
    ]),
    ("Analyze", [
        ("pages/visualization.py", "Visualizations", "visualize"),
        ("pages/insights.py", "AI Insights", "ai_insights"),
        ("pages/chat.py", "Chat with Data", "chat"),
        ("pages/statistics.py", "Statistics", "statistics"),
        ("pages/customer_analytics.py", "Customer Analytics", "customers_nav"),
    ]),
    ("Predict", [
        ("pages/forecasting.py", "Forecasting", "forecasting"),
        ("pages/anomaly.py", "Anomaly Detection", "anomaly_nav"),
    ]),
    ("Export", [
        ("pages/reports.py", "Reports & Export", "reports"),
    ]),
]


def render_sidebar_status() -> None:
    apply_theme()
    with st.sidebar:
        # ---- Brand ----
        st.markdown(
            f"""
            <div style="display:flex; align-items:center; gap:10px; padding: 6px 0 2px 0;">
                <div style="width:34px; height:34px; border-radius:9px;
                            background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
                            display:flex; align-items:center; justify-content:center; flex-shrink:0;
                            box-shadow: 0 6px 16px rgba(79,70,229,0.32);">
                    {span("brand", 19, "#FFFFFF")}
                </div>
                <div>
                    <div style="font-size:1.15rem; font-weight:800; letter-spacing:-0.02em; color:var(--if-text); line-height:1.2;">{APP_NAME}</div>
                    <div style="font-size:0.72rem; color: var(--if-text-faint); font-weight:500;">{APP_TAGLINE}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        # ---- Navigation ----
        for section_label, items in NAV_SECTIONS:
            st.markdown(f'<div class="if-nav-section">{section_label}</div>', unsafe_allow_html=True)
            for page_path, label, icon_key in items:
                st.page_link(page_path, label=label, icon=md(icon_key))

        st.divider()

        # ---- Dataset status ----
        if DatasetManager.has_dataset():
            state = DatasetManager.get()
            st.markdown(
                f"""
                <div style="display:flex; align-items:center; gap:8px; padding:10px 12px;
                            background: linear-gradient(155deg, #FFFFFF 0%, #F7F8FF 100%); box-shadow: var(--if-shadow-sm);
                            border: 1px solid var(--if-border); border-radius: 10px; margin-bottom:8px;">
                    {span("database", 16, "var(--if-accent)")}
                    <div style="overflow:hidden;">
                        <div style="font-size:0.82rem; font-weight:600; color:var(--if-text); white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{state.dataset_name}</div>
                        <div style="font-size:0.72rem; color:var(--if-text-faint);">{state.metadata.get('rows', 0):,} rows · {state.metadata.get('columns', 0)} columns</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Clear dataset", use_container_width=True, icon=md("delete")):
                DatasetManager.clear()
                st.rerun()
        else:
            st.info("No dataset loaded", icon=md("info"))

        # ---- Creator credit (bottom) ----
        st.markdown(
            f"""
            <div style="margin-top: 22px; padding-top: 14px; border-top: 1px solid var(--if-border-soft);">
                <div class="if-creator-credit">
                    <div class="if-creator-avatar">{CREATOR_INITIALS}</div>
                    <div class="if-creator-text">
                        <div class="if-creator-label">Built by</div>
                        <div class="if-creator-name">{CREATOR_NAME}</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
