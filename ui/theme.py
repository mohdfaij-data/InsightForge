"""Centralized premium dark theme for InsightForge.

This is the single source of visual truth for the whole app. It is
injected via ui.sidebar.render_sidebar_status(), which every page calls
first — so the design is consistent everywhere instead of only on Home.
"""
from __future__ import annotations

import streamlit as st

_THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..600,0..1,-50..200&display=swap');

.if-icon {
    font-family: 'Material Symbols Outlined';
    font-weight: normal;
    font-style: normal;
    display: inline-flex;
    align-items: center;
    line-height: 1;
    letter-spacing: normal;
    text-transform: none;
    white-space: nowrap;
    word-wrap: normal;
    direction: ltr;
    -webkit-font-smoothing: antialiased;
    font-variation-settings: 'FILL' 0, 'wght' 380, 'GRAD' 0, 'opsz' 24;
    vertical-align: middle;
}

:root {
    --if-bg: #080D18;
    --if-bg-elevated: #101827;
    --if-card: #131D2E;
    --if-card-hover: #172338;
    --if-border: #243149;
    --if-border-soft: #1B2538;
    --if-accent: #5B7CFA;
    --if-accent-soft: rgba(91, 124, 250, 0.12);
    --if-accent-glow: rgba(91, 124, 250, 0.25);
    --if-success: #22C55E;
    --if-warning: #F59E0B;
    --if-danger: #EF4444;
    --if-text: #F3F6FC;
    --if-text-muted: #94A3B8;
    --if-text-faint: #64748B;
}

html, body, .stApp {
    background: radial-gradient(circle at 15% 0%, #0D1524 0%, #080D18 45%) fixed;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--if-text);
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D1119 0%, #0A0D12 100%);
    border-right: 1px solid var(--if-border-soft);
}
/* Hide Streamlit's auto-generated page list — replaced by our own grouped nav */
[data-testid="stSidebarNav"] { display: none; }

[data-testid="stSidebar"] .stButton button {
    background: transparent;
    border: 1px solid var(--if-border);
    color: var(--if-text-muted);
    border-radius: 8px;
    font-weight: 500;
    transition: all 0.15s ease;
}
[data-testid="stSidebar"] .stButton button:hover {
    border-color: var(--if-accent);
    color: var(--if-accent);
    background: var(--if-accent-soft);
}

/* ---------- Custom sidebar nav (st.page_link) ---------- */
[data-testid="stSidebar"] [data-testid="stPageLink"] {
    border-radius: 8px;
    padding: 2px 6px;
    margin: 1px 0;
    transition: background 0.15s ease;
}
[data-testid="stSidebar"] [data-testid="stPageLink"]:hover {
    background: var(--if-accent-soft);
}
[data-testid="stSidebar"] [data-testid="stPageLink"] p {
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    color: var(--if-text-muted) !important;
}
[data-testid="stSidebar"] [data-testid="stPageLink"][aria-current="page"] {
    background: var(--if-accent-soft);
    border-left: 2px solid var(--if-accent);
}
[data-testid="stSidebar"] [data-testid="stPageLink"][aria-current="page"] p {
    color: var(--if-accent) !important;
    font-weight: 600 !important;
}
.if-nav-section {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: var(--if-text-faint);
    margin: 18px 0 4px 6px;
}
.if-nav-section:first-of-type { margin-top: 4px; }

/* ---------- Headings ---------- */
h1, h2, h3, h4 {
    font-family: 'Inter', sans-serif;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--if-text);
}
h1 { font-size: 2.1rem !important; }
h2, .stMarkdown h2 { font-size: 1.5rem !important; }
h3, .stMarkdown h3 { font-size: 1.15rem !important; font-weight: 600; }

p, .stMarkdown, .stCaption, label {
    color: var(--if-text-muted);
}

/* ---------- Metric cards (st.metric) ---------- */
div[data-testid="stMetric"] {
    background: linear-gradient(155deg, var(--if-card) 0%, var(--if-bg-elevated) 100%);
    border: 1px solid var(--if-border);
    border-radius: 14px;
    padding: 18px 20px;
    box-shadow: 0 1px 2px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.02);
    transition: border-color 0.2s ease, transform 0.15s ease, box-shadow 0.2s ease;
}
div[data-testid="stMetric"]:hover {
    border-color: rgba(91, 124, 250, 0.4);
    transform: translateY(-2px);
    box-shadow: 0 10px 28px rgba(91, 124, 250, 0.14), 0 1px 2px rgba(0,0,0,0.4);
}
div[data-testid="stMetricLabel"] {
    color: var(--if-text-faint) !important;
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
div[data-testid="stMetricValue"] {
    color: var(--if-text) !important;
    font-weight: 700 !important;
    font-size: 1.6rem !important;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.01em;
}
div[data-testid="stMetricDelta"] svg { display: none; }

/* ---------- Containers used as cards (st.container(border=True)) ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--if-card);
    border: 1px solid var(--if-border) !important;
    border-radius: 14px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.35);
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(91, 124, 250, 0.3) !important;
    box-shadow: 0 8px 24px rgba(0,0,0,0.28);
}

/* ---------- Buttons ---------- */
.stButton button {
    border-radius: 9px;
    font-weight: 600;
    letter-spacing: 0.01em;
    transition: all 0.15s cubic-bezier(0.4, 0, 0.2, 1);
    border: 1px solid var(--if-border);
    display: inline-flex;
    align-items: center;
    gap: 6px;
}
.stButton button p { display: inline-flex; align-items: center; gap: 6px; }
.stButton button[kind="primary"] {
    background: linear-gradient(135deg, #5B7CFA 0%, #4A63D8 100%);
    border: none;
    box-shadow: 0 4px 14px rgba(91, 124, 250, 0.28), inset 0 1px 0 rgba(255,255,255,0.12);
}
.stButton button[kind="primary"]:hover {
    box-shadow: 0 6px 22px rgba(91, 124, 250, 0.45), inset 0 1px 0 rgba(255,255,255,0.16);
    transform: translateY(-1px);
}
.stButton button[kind="primary"]:active { transform: translateY(0); }
.stButton button[kind="secondary"]:hover {
    border-color: var(--if-accent);
    color: var(--if-accent);
    background: var(--if-accent-soft);
}
.stDownloadButton button {
    border-radius: 9px;
    border: 1px solid var(--if-border);
    font-weight: 500;
}
.stDownloadButton button:hover {
    border-color: var(--if-accent);
    color: var(--if-accent);
    background: var(--if-accent-soft);
}

/* ---------- Tabs ---------- */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    border-bottom: 1px solid var(--if-border-soft);
}
.stTabs [data-baseweb="tab"] {
    color: var(--if-text-faint);
    font-weight: 600;
    font-size: 0.9rem;
    padding: 10px 16px;
    border-radius: 8px 8px 0 0;
    transition: color 0.15s ease, background 0.15s ease;
}
.stTabs [data-baseweb="tab"]:hover { color: var(--if-text-muted); }
.stTabs [aria-selected="true"] {
    color: var(--if-accent) !important;
    background: var(--if-accent-soft);
    border-bottom: 2px solid var(--if-accent);
}

/* ---------- Inputs ---------- */
.stTextInput input, .stTextArea textarea, .stNumberInput input, .stSelectbox div[data-baseweb="select"] {
    background: var(--if-bg-elevated) !important;
    border: 1px solid var(--if-border) !important;
    border-radius: 8px !important;
    color: var(--if-text) !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: var(--if-accent) !important;
    box-shadow: 0 0 0 1px var(--if-accent) !important;
}
.stSlider [data-baseweb="slider"] div[role="slider"] {
    background-color: var(--if-accent) !important;
}

/* ---------- DataFrames / tables ---------- */
div[data-testid="stDataFrame"] {
    border: 1px solid var(--if-border);
    border-radius: 12px;
    overflow: hidden;
}

/* ---------- Alerts ---------- */
div[data-testid="stAlert"] {
    border-radius: 10px;
    border: 1px solid var(--if-border);
}

/* ---------- Progress bar ---------- */
.stProgress div[role="progressbar"] > div {
    background: linear-gradient(90deg, #5B8DEF, #34D399);
}

/* ---------- Expander ---------- */
details {
    background: var(--if-bg-elevated);
    border: 1px solid var(--if-border-soft);
    border-radius: 10px;
}
summary {
    font-weight: 600;
    color: var(--if-text-muted);
}

/* ---------- Chat ---------- */
[data-testid="stChatMessage"] {
    background: var(--if-card);
    border: 1px solid var(--if-border);
    border-radius: 14px;
}

/* ---------- Dividers ---------- */
hr {
    border-color: var(--if-border-soft) !important;
    margin: 1.6rem 0 !important;
}

/* ---------- Scrollbar ---------- */
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: var(--if-bg); }
::-webkit-scrollbar-thumb { background: var(--if-border); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--if-accent); }

/* ---------- Custom component classes (used via st.markdown html) ---------- */
.if-hero-title {
    font-size: 2.7rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    background: linear-gradient(135deg, #FFFFFF 0%, #A8B4CC 60%, #7C8CB5 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0;
    line-height: 1.15;
}
.if-hero-tagline {
    font-size: 1.05rem;
    color: var(--if-text-faint);
    margin-top: 4px;
    font-weight: 500;
}
.if-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 13px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    border: 1px solid var(--if-border);
    background: linear-gradient(155deg, var(--if-bg-elevated) 0%, var(--if-card) 100%);
    color: var(--if-text-muted);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.03);
}
.if-badge-accent {
    border-color: rgba(91, 124, 250, 0.35);
    color: var(--if-accent);
    background: var(--if-accent-soft);
}
.if-kpi-card {
    background: linear-gradient(155deg, var(--if-card) 0%, var(--if-bg-elevated) 100%);
    border: 1px solid var(--if-border);
    border-radius: 14px;
    padding: 18px 20px;
    height: 100%;
    box-shadow: 0 1px 2px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.02);
    transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.15s ease;
}
.if-kpi-card:hover {
    border-color: rgba(91, 124, 250, 0.4);
    box-shadow: 0 10px 28px rgba(91, 124, 250, 0.14), 0 1px 2px rgba(0,0,0,0.4);
    transform: translateY(-2px);
}
.if-kpi-label {
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--if-text-faint);
    display: flex;
    align-items: center;
    gap: 7px;
}
.if-kpi-value {
    font-size: 1.75rem;
    font-weight: 800;
    color: var(--if-text);
    margin-top: 7px;
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
}
.if-kpi-delta-up { color: var(--if-success); font-weight: 600; font-size: 0.85rem; display:flex; align-items:center; gap:4px; margin-top: 4px; }
.if-kpi-delta-down { color: var(--if-danger); font-weight: 600; font-size: 0.85rem; display:flex; align-items:center; gap:4px; margin-top: 4px; }
.if-kpi-delta-neutral { color: var(--if-text-faint); font-weight: 600; font-size: 0.85rem; margin-top: 4px; }

.if-empty-state {
    text-align: center;
    padding: 70px 30px;
    border: 1px dashed var(--if-border);
    border-radius: 16px;
    background: var(--if-bg-elevated);
    margin-top: 20px;
}
.if-empty-state .if-icon { font-size: 34px; color: var(--if-text-faint); margin-bottom: 10px; }
.if-empty-state h3 { color: var(--if-text); margin-bottom: 6px; }
.if-empty-state p { color: var(--if-text-faint); }

.if-section-eyebrow {
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: var(--if-accent);
    margin-bottom: 3px;
    display: flex;
    align-items: center;
    gap: 6px;
}

.if-creator-credit {
    display: flex;
    align-items: center;
    gap: 9px;
    padding: 8px 0 4px 0;
}
.if-creator-avatar {
    width: 26px;
    height: 26px;
    border-radius: 7px;
    background: linear-gradient(135deg, #8B5CF6 0%, #5B7CFA 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.68rem;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -0.02em;
    flex-shrink: 0;
    box-shadow: 0 2px 8px rgba(139, 92, 246, 0.35);
}
.if-creator-text { line-height: 1.25; }
.if-creator-label {
    font-size: 0.62rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: var(--if-text-faint);
}
.if-creator-name {
    font-size: 0.82rem;
    font-weight: 700;
    color: var(--if-text-muted);
    letter-spacing: -0.01em;
    background: linear-gradient(135deg, #C7D2FE 0%, #93C5FD 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

/* Hide Streamlit chrome we don't want */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
</style>
"""


def apply_theme() -> None:
    st.markdown(_THEME_CSS, unsafe_allow_html=True)
