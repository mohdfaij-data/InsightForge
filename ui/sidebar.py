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
            <div class="if-creator-card">
                <div class="if-creator-credit">
                    <div class="if-creator-avatar">{CREATOR_INITIALS}</div>
                    <div class="if-creator-text">
                        <div class="if-creator-label">Built by</div>
                        <div class="if-creator-name">{CREATOR_NAME}</div>
                        <div class="if-creator-role">Data Analyst · Founder of VINFAYZ</div>
                    </div>
                </div>
                <div class="if-social-row">
                    <a class="if-social-link" href="https://linkedin.com/in/mohdfaij-data" target="_blank" rel="noopener" title="Mohd Faij on LinkedIn"><svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor" aria-hidden="true"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg><span>LinkedIn</span></a>
                    <a class="if-social-link" href="https://github.com/mohdfaij-data" target="_blank" rel="noopener" title="Mohd Faij on GitHub"><svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor" aria-hidden="true"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg><span>GitHub</span></a>
                    <a class="if-social-link" href="https://vinfayz.xyz" target="_blank" rel="noopener" title="VINFAYZ website"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.7 3.8 9S14.5 18.4 12 21c-2.5-2.6-3.8-5.7-3.8-9S9.5 5.6 12 3z" fill="none" stroke="currentColor" stroke-width="2"/></svg><span>Website</span></a>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
