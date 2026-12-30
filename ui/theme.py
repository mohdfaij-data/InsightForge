"""Centralized premium white theme for InsightForge.

Single source of visual truth for the whole app. Injected via
ui.sidebar.render_sidebar_status(), which every page calls first — so the
design is consistent everywhere instead of only on Home.

Design language: clean white surfaces on a soft pearl background, ink-navy
text, one indigo accent, hairline borders and soft layered shadows.
No dark panels, no heavy gradients — restraint is what reads as premium.
"""
from __future__ import annotations

import streamlit as st

_THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500&display=swap');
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
    width: 1em;
    height: 1em;
    overflow: hidden;
    flex: 0 0 auto;
    justify-content: center;
}

:root {
    --if-bg: #F5F7FC;
    --if-bg-elevated: #FFFFFF;
    --if-card: #FFFFFF;
    --if-card-hover: #FBFCFF;
    --if-border: #E3E9F4;
    --if-border-soft: #EDF1F8;
    --if-accent: #4F46E5;
    --if-accent-2: #7C3AED;
    --if-accent-soft: rgba(79, 70, 229, 0.08);
    --if-accent-glow: rgba(79, 70, 229, 0.18);
    --if-success: #059669;
    --if-warning: #D97706;
    --if-danger: #DC2626;
    --if-text: #0B1220;
    --if-text-muted: #475569;
    --if-text-faint: #8494AB;
    --if-shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.04), 0 1px 3px rgba(15, 23, 42, 0.03);
    --if-shadow-md: 0 4px 16px rgba(15, 23, 42, 0.06), 0 1px 3px rgba(15, 23, 42, 0.04);
    --if-shadow-lg: 0 16px 40px rgba(79, 70, 229, 0.10), 0 4px 14px rgba(15, 23, 42, 0.05);
}

html, body, .stApp {
    background:
        radial-gradient(1100px 520px at 85% -10%, rgba(124, 58, 237, 0.07), transparent 60%),
        radial-gradient(900px 480px at -10% 0%, rgba(37, 99, 235, 0.06), transparent 55%),
        var(--if-bg);
    background-attachment: fixed;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--if-text);
    -webkit-font-smoothing: antialiased;
}

/* ---------- Layout ---------- */
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"], .block-container {
    padding-top: 0.65rem;
    padding-bottom: 2.6rem;
    padding-left: 2.4rem;
    padding-right: 2.4rem;
    max-width: 1300px;
}
[data-testid="stMain"] [data-testid="stVerticalBlock"] { gap: 0.8rem; }
[data-testid="stMain"] [data-testid="stHorizontalBlock"] { gap: 1rem; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: rgba(255, 255, 255, 0.92);
    backdrop-filter: blur(14px);
    border-right: 1px solid var(--if-border-soft);
    box-shadow: 8px 0 32px rgba(15, 23, 42, 0.03);
}
[data-testid="stSidebarContent"] { padding-top: 0.3rem !important; }
[data-testid="stSidebarHeader"] { height: 1.35rem !important; min-height: 0 !important; padding: 0 0.4rem !important; }
[data-testid="stSidebarUserContent"] { padding-top: 0.1rem !important; }
[data-testid="stSidebar"] [data-testid="stElementContainer"] { margin: 0 !important; }
[data-testid="stSidebar"] { min-width: 262px; max-width: 262px; }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.1rem; }
[data-testid="stSidebar"] hr { margin: 0.7rem 0 !important; }
/* Hide Streamlit's auto-generated page list — replaced by our own grouped nav */
[data-testid="stSidebarNav"] { display: none; }

[data-testid="stSidebar"] .stButton button {
    background: #FFFFFF;
    border: 1px solid var(--if-border);
    color: var(--if-text-muted);
    border-radius: 10px;
    font-weight: 600;
    box-shadow: var(--if-shadow-sm);
    transition: all 0.16s ease;
}
[data-testid="stSidebar"] .stButton button:hover {
    border-color: rgba(79, 70, 229, 0.45);
    color: var(--if-accent);
    background: var(--if-accent-soft);
}

/* ---------- Custom sidebar nav (st.page_link) ---------- */
[data-testid="stSidebar"] [data-testid="stPageLink"] {
    border-radius: 10px;
    padding: 7px 10px;
    margin: 0;
    border: 1px solid transparent;
    transition: background 0.15s ease, border-color 0.15s ease, transform 0.15s ease;
}
[data-testid="stSidebar"] [data-testid="stPageLink"]:hover {
    background: #F1F4FB;
    transform: translateX(2px);
}
[data-testid="stSidebar"] [data-testid="stPageLink"] p {
    font-size: 0.875rem !important;
    font-weight: 550 !important;
    color: var(--if-text-muted) !important;
}
[data-testid="stSidebar"] [data-testid="stPageLink"] svg { color: var(--if-text-faint); }
[data-testid="stSidebar"] [data-testid="stPageLink"][aria-current="page"] {
    background: linear-gradient(120deg, rgba(79,70,229,0.10), rgba(124,58,237,0.07));
    border-color: rgba(79, 70, 229, 0.18);
    box-shadow: var(--if-shadow-sm);
}
[data-testid="stSidebar"] [data-testid="stPageLink"][aria-current="page"] p {
    color: var(--if-accent) !important;
    font-weight: 700 !important;
}
[data-testid="stSidebar"] [data-testid="stPageLink"][aria-current="page"] svg { color: var(--if-accent); }
.if-nav-section {
    font-size: 0.66rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: var(--if-text-faint);
    margin: 15px 0 4px 10px;
}
.if-nav-section:first-of-type { margin-top: 4px; }

/* ---------- Headings & text ---------- */
h1, h2, h3, h4 {
    font-family: 'Inter', sans-serif;
    font-weight: 800;
    letter-spacing: -0.025em;
    color: var(--if-text);
}
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 { color: var(--if-text) !important; }
h1 { font-size: 2.15rem !important; }
h2, .stMarkdown h2 { font-size: 1.55rem !important; }
h3, .stMarkdown h3 { font-size: 1.16rem !important; font-weight: 750; }
h4, .stMarkdown h4 { font-size: 1.02rem !important; font-weight: 750; }
p, .stMarkdown, label { color: var(--if-text-muted); }
[data-testid="stCaptionContainer"], .stCaption { color: var(--if-text-faint) !important; }
a { color: var(--if-accent); }

/* ---------- Metric cards (st.metric) ---------- */
div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid var(--if-border-soft);
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: var(--if-shadow-sm);
    transition: border-color 0.2s ease, transform 0.16s ease, box-shadow 0.2s ease;
}
div[data-testid="stMetric"]:hover {
    border-color: rgba(79, 70, 229, 0.30);
    transform: translateY(-2px);
    box-shadow: var(--if-shadow-md);
}
div[data-testid="stMetricLabel"] {
    color: var(--if-text-faint) !important;
    font-size: 0.74rem !important;
    font-weight: 700 !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
div[data-testid="stMetricValue"] {
    color: var(--if-text) !important;
    font-weight: 800 !important;
    font-size: 1.62rem !important;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
}
div[data-testid="stMetricDelta"] svg { display: none; }

/* ---------- Containers used as cards ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border: 1px solid var(--if-border-soft) !important;
    border-radius: 18px !important;
    box-shadow: var(--if-shadow-sm);
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(79, 70, 229, 0.22) !important;
    box-shadow: var(--if-shadow-md);
}

/* ---------- Buttons ---------- */
.stButton button, .stDownloadButton button, [data-testid="stFormSubmitButton"] button {
    border-radius: 11px;
    font-weight: 650;
    letter-spacing: 0.005em;
    min-height: 2.65rem;
    transition: all 0.16s cubic-bezier(0.4, 0, 0.2, 1);
    border: 1px solid var(--if-border);
    background: #FFFFFF;
    color: var(--if-text);
    box-shadow: var(--if-shadow-sm);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
}
.stButton button p, .stDownloadButton button p { display: inline-flex; align-items: center; gap: 6px; font-weight: 650; }
.stButton button, .stDownloadButton button { white-space: normal; height: auto; min-height: 2.75rem; padding: 0.55rem 1.1rem; line-height: 1.25; }
.stButton button[kind="primary"], [data-testid="stFormSubmitButton"] button[kind="primary"] {
    background: linear-gradient(120deg, #4F46E5 0%, #6D28D9 100%);
    border: 1px solid rgba(79, 70, 229, 0.55);
    color: #FFFFFF;
    box-shadow: 0 8px 22px rgba(79, 70, 229, 0.28), inset 0 1px 0 rgba(255,255,255,0.18);
}
.stButton button[kind="primary"] p { color: #FFFFFF; }
.stButton button[kind="primary"]:hover {
    box-shadow: 0 12px 30px rgba(79, 70, 229, 0.36), inset 0 1px 0 rgba(255,255,255,0.2);
    transform: translateY(-1px);
    color: #FFFFFF;
}
.stButton button[kind="primary"]:active { transform: translateY(0) scale(0.99); }
.stButton button[kind="secondary"]:hover, .stDownloadButton button:hover {
    border-color: rgba(79, 70, 229, 0.45);
    color: var(--if-accent);
    background: #F7F8FF;
    transform: translateY(-1px);
    box-shadow: var(--if-shadow-md);
}
.stButton button:focus-visible, .stDownloadButton button:focus-visible {
    outline: 3px solid rgba(79, 70, 229, 0.30);
    outline-offset: 2px;
}

/* ---------- Tabs (pill style) ---------- */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background: rgba(255,255,255,0.75);
    border: 1px solid var(--if-border-soft);
    border-radius: 14px;
    padding: 6px;
    box-shadow: var(--if-shadow-sm);
    width: fit-content;
    max-width: 100%;
    flex-wrap: wrap;
}
.stTabs [data-baseweb="tab"] {
    color: var(--if-text-muted);
    font-weight: 650;
    font-size: 0.9rem;
    padding: 8px 16px;
    border-radius: 10px;
    transition: color 0.15s ease, background 0.15s ease, box-shadow 0.15s ease;
}
.stTabs [data-baseweb="tab"]:hover { color: var(--if-accent); background: var(--if-accent-soft); }
.stTabs [aria-selected="true"] {
    color: #FFFFFF !important;
    background: linear-gradient(120deg, #4F46E5, #6D28D9) !important;
    box-shadow: 0 6px 18px rgba(79, 70, 229, 0.28);
}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
.stTabs [data-baseweb="tab-panel"] { padding-top: 1.1rem; }
[data-testid="stTabs"] [role="tablist"] {
    gap: 6px;
    background: rgba(255,255,255,0.8);
    border: 1px solid var(--if-border-soft);
    border-radius: 14px;
    padding: 6px;
    box-shadow: var(--if-shadow-sm);
    width: fit-content;
    max-width: 100%;
    flex-wrap: wrap;
}
[data-testid="stTabs"] [data-testid="stTab"] {
    color: var(--if-text-muted);
    font-weight: 650;
    font-size: 0.9rem;
    padding: 8px 16px;
    border-radius: 10px;
    transition: color 0.15s ease, background 0.15s ease, box-shadow 0.15s ease;
}
[data-testid="stTabs"] [data-testid="stTab"] p { color: inherit !important; font-weight: 650; }
[data-testid="stTabs"] [data-testid="stTab"]:hover { color: var(--if-accent); background: var(--if-accent-soft); }
[data-testid="stTabs"] [data-testid="stTab"][aria-selected="true"] {
    color: #FFFFFF;
    background: linear-gradient(120deg, #4F46E5, #6D28D9);
    box-shadow: 0 6px 18px rgba(79, 70, 229, 0.28);
}
[data-testid="stTabs"] .react-aria-SelectionIndicator { display: none; }
[data-testid="stTabs"] [role="tabpanel"] { padding-top: 1.1rem; }

/* ---------- Inputs ---------- */
.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stDateInput input, .stTimeInput input {
    background: #FFFFFF !important;
    border: 1px solid var(--if-border) !important;
    border-radius: 11px !important;
    color: var(--if-text) !important;
    box-shadow: var(--if-shadow-sm);
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border: 1px solid var(--if-border) !important;
    border-radius: 11px !important;
    color: var(--if-text) !important;
    box-shadow: var(--if-shadow-sm);
}
.stTextInput input:focus, .stTextArea textarea:focus, .stNumberInput input:focus {
    border-color: var(--if-accent) !important;
    box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.14) !important;
}
[data-baseweb="popover"] [role="listbox"], [data-baseweb="menu"] {
    background: #FFFFFF !important;
    border: 1px solid var(--if-border-soft) !important;
    border-radius: 12px !important;
    box-shadow: var(--if-shadow-lg) !important;
}
[data-baseweb="tag"] {
    background: var(--if-accent-soft) !important;
    color: var(--if-accent) !important;
    border-radius: 8px !important;
    font-weight: 600;
}
.stSlider [data-baseweb="slider"] div[role="slider"] {
    background-color: var(--if-accent) !important;
    border: 2px solid #FFFFFF !important;
    box-shadow: 0 2px 8px rgba(79,70,229,0.35);
}
[data-testid="stCheckbox"] label, [data-testid="stRadio"] label { color: var(--if-text-muted); font-weight: 550; }

/* ---------- File uploader ---------- */
[data-testid="stFileUploaderDropzone"] {
    background: linear-gradient(160deg, #FFFFFF, #F7F8FF) !important;
    border: 1.5px dashed rgba(79, 70, 229, 0.35) !important;
    border-radius: 18px !important;
    padding: 26px !important;
    transition: border-color 0.18s ease, background 0.18s ease;
}
[data-testid="stFileUploaderDropzone"]:hover {
    border-color: var(--if-accent) !important;
    background: #F4F5FF !important;
}
[data-testid="stFileUploaderDropzone"] button p { color: #FFFFFF !important; }
[data-testid="stFileUploaderDropzone"] button {
    background: linear-gradient(120deg, #4F46E5, #6D28D9) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    box-shadow: 0 6px 18px rgba(79,70,229,0.28);
}

/* ---------- DataFrames / tables ---------- */
div[data-testid="stDataFrame"], div[data-testid="stTable"] {
    border: 1px solid var(--if-border-soft);
    border-radius: 14px;
    overflow: hidden;
    background: #FFFFFF;
    box-shadow: var(--if-shadow-sm);
}

/* ---------- Alerts ---------- */
div[data-testid="stAlert"] {
    border-radius: 14px;
    border: 1px solid var(--if-border-soft);
    background: #FFFFFF;
    box-shadow: var(--if-shadow-sm);
    color: var(--if-text-muted);
}

/* ---------- Progress ---------- */
.stProgress div[role="progressbar"] {
    background: #E8ECF6 !important;
    border-radius: 999px;
}
.stProgress div[role="progressbar"] > div {
    background: linear-gradient(90deg, #4F46E5, #7C3AED, #0EA5A4) !important;
    border-radius: 999px;
}

/* ---------- Expander ---------- */
[data-testid="stExpander"] details {
    background: #FFFFFF;
    border: 1px solid var(--if-border-soft);
    border-radius: 14px;
    box-shadow: var(--if-shadow-sm);
    overflow: hidden;
}
[data-testid="stExpander"] summary { font-weight: 650; color: var(--if-text); padding: 12px 16px; }
[data-testid="stExpander"] summary:hover { color: var(--if-accent); }

/* ---------- Chat ---------- */
[data-testid="stChatMessage"] {
    background: #FFFFFF;
    border: 1px solid var(--if-border-soft);
    border-radius: 18px;
    box-shadow: var(--if-shadow-sm);
    padding: 14px 18px;
}
[data-testid="stChatInput"] {
    background: #FFFFFF;
    border: 1px solid var(--if-border);
    border-radius: 16px;
    box-shadow: var(--if-shadow-md);
}
[data-testid="stChatInput"] textarea { color: var(--if-text) !important; }

/* ---------- Plotly ---------- */
[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    border-radius: 14px;
}
.js-plotly-plot .plotly .modebar { opacity: 0; transition: opacity 0.18s ease; }
[data-testid="stPlotlyChart"]:hover .js-plotly-plot .plotly .modebar { opacity: 1; }

/* ---------- Dividers & scrollbar ---------- */
hr { border-color: var(--if-border-soft) !important; margin: 1.7rem 0 !important; }
::-webkit-scrollbar { width: 9px; height: 9px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #CBD5E6; border-radius: 999px; border: 2px solid var(--if-bg); }
::-webkit-scrollbar-thumb:hover { background: var(--if-accent); }

/* ---------- Hero / home ---------- */
.if-hero {
    background:
        radial-gradient(720px 340px at 88% -20%, rgba(124,58,237,0.14), transparent 62%),
        radial-gradient(640px 320px at -5% 110%, rgba(14,165,164,0.10), transparent 60%),
        linear-gradient(160deg, #FFFFFF 0%, #F8F9FF 100%);
    border: 1px solid var(--if-border-soft);
    border-radius: 26px;
    padding: clamp(28px, 4.5vw, 54px);
    box-shadow: var(--if-shadow-md);
    margin-bottom: 22px;
}
.if-hero-title {
    font-size: clamp(2.3rem, 4.6vw, 3.6rem) !important;
    font-weight: 900;
    letter-spacing: -0.04em;
    line-height: 1.05 !important;
    color: var(--if-text);
    margin: 14px 0 0 0;
}
.if-hero-title .if-grad {
    background: linear-gradient(100deg, #4F46E5 0%, #7C3AED 55%, #0EA5A4 110%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}
.if-hero-tagline {
    font-size: clamp(1rem, 1.6vw, 1.14rem) !important;
    color: var(--if-text-muted);
    margin-top: 14px;
    font-weight: 500;
    line-height: 1.6;
    max-width: 680px;
}
.if-hero-stats {
    display: flex; flex-wrap: wrap; gap: 10px; margin-top: 24px;
}
.if-hero-stat {
    background: rgba(255,255,255,0.85);
    border: 1px solid var(--if-border-soft);
    border-radius: 14px;
    padding: 10px 16px;
    box-shadow: var(--if-shadow-sm);
    font-size: 0.84rem; color: var(--if-text-muted); font-weight: 550;
}
.if-hero-stat b { color: var(--if-text); font-weight: 800; }

.if-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    border: 1px solid var(--if-border);
    background: #FFFFFF;
    color: var(--if-text-muted);
    box-shadow: var(--if-shadow-sm);
}
.if-badge-accent {
    border-color: rgba(79, 70, 229, 0.28);
    color: var(--if-accent);
    background: var(--if-accent-soft);
}

/* ---------- Cards ---------- */
.if-kpi-card, .if-feature-card {
    background: #FFFFFF;
    border: 1px solid var(--if-border-soft);
    border-radius: 18px;
    padding: 19px 21px;
    height: 100%;
    min-height: 118px;
    box-sizing: border-box;
    box-shadow: var(--if-shadow-sm);
    transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.16s ease;
}
.if-kpi-card:hover, .if-feature-card:hover {
    border-color: rgba(79, 70, 229, 0.30);
    box-shadow: var(--if-shadow-lg);
    transform: translateY(-3px);
}
.if-feature-icon {
    width: 42px; height: 42px; border-radius: 12px;
    background: linear-gradient(140deg, rgba(79,70,229,0.12), rgba(124,58,237,0.08));
    border: 1px solid rgba(79,70,229,0.14);
    display: flex; align-items: center; justify-content: center;
}
.if-feature-title { font-weight: 800; margin-top: 14px; color: var(--if-text); letter-spacing: -0.01em; }
.if-feature-desc { font-size: 0.87rem; color: var(--if-text-faint); margin-top: 7px; line-height: 1.55; }

.if-kpi-card { min-height: 158px; margin-bottom: 4px; }
.if-kpi-label {
    font-size: 0.73rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: var(--if-text-faint);
    display: flex;
    align-items: center;
    gap: 7px;
}
.if-kpi-value {
    font-size: 1.85rem;
    font-weight: 850;
    color: var(--if-text);
    margin-top: 8px;
    letter-spacing: -0.03em;
    font-variant-numeric: tabular-nums;
}
.if-kpi-delta-up { color: var(--if-success); font-weight: 700; font-size: 0.85rem; display:flex; align-items:center; gap:4px; margin-top: 5px; }
.if-kpi-delta-down { color: var(--if-danger); font-weight: 700; font-size: 0.85rem; display:flex; align-items:center; gap:4px; margin-top: 5px; }
.if-kpi-delta-neutral { color: var(--if-text-faint); font-weight: 650; font-size: 0.85rem; margin-top: 5px; }

.if-step-num {
    width: 30px; height: 30px; border-radius: 999px;
    background: linear-gradient(130deg, #4F46E5, #7C3AED);
    color: #FFFFFF; font-weight: 800; font-size: 0.85rem;
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 6px 16px rgba(79,70,229,0.30);
    flex-shrink: 0;
}

.if-empty-state {
    text-align: center;
    padding: 42px 44px 96px;
    border: 1.5px dashed rgba(79, 70, 229, 0.32);
    border-radius: 24px;
    background: linear-gradient(165deg, #FFFFFF 0%, #F7F8FF 100%);
    margin: 26px auto 0;
    max-width: 700px;
    box-shadow: var(--if-shadow-md);
}
.if-empty-icon-tile {
    width: 66px; height: 66px;
    margin: 0 auto 18px;
    border-radius: 19px;
    background: linear-gradient(140deg, rgba(79,70,229,0.13), rgba(124,58,237,0.09));
    border: 1px solid rgba(79, 70, 229, 0.16);
    box-shadow: var(--if-shadow-sm);
    display: flex; align-items: center; justify-content: center;
}
.if-empty-state h3 { color: var(--if-text); font-size: 1.38rem !important; margin: 0 0 8px; letter-spacing: -0.015em; }
.if-empty-state p { color: var(--if-text-muted); max-width: 470px; margin: 0 auto; line-height: 1.6; font-size: 0.97rem; }
.st-key-if_empty_actions {
    max-width: 700px;
    margin: -80px auto 0;
    padding: 0 44px;
    position: relative;
    z-index: 2;
}
.st-key-if_empty_actions [data-testid="stHorizontalBlock"] { gap: 0.7rem; }

.if-section-eyebrow {
    font-size: 0.72rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.11em;
    color: var(--if-accent);
    margin-bottom: 5px;
    display: flex;
    align-items: center;
    gap: 6px;
}

/* ---------- Creator credit ---------- */
.if-creator-credit { display: flex; align-items: center; gap: 10px; padding: 8px 0 4px 0; }
.if-creator-avatar {
    width: 30px; height: 30px; border-radius: 9px;
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
    display: flex; align-items: center; justify-content: center;
    font-size: 0.7rem; font-weight: 850; color: #FFFFFF;
    letter-spacing: -0.02em; flex-shrink: 0;
    box-shadow: 0 4px 12px rgba(79, 70, 229, 0.32);
}
.if-creator-text { line-height: 1.25; }
.if-creator-label {
    font-size: 0.62rem; font-weight: 800;
    text-transform: uppercase; letter-spacing: 0.09em;
    color: var(--if-text-faint);
}
.if-creator-name { font-size: 0.92rem; font-weight: 800; color: var(--if-text); letter-spacing: -0.01em; }
.if-creator-role { font-size: 0.66rem; color: var(--if-text-faint); margin-top: 1px; white-space: nowrap; }
.if-creator-card {
    margin-top: 18px;
    padding: 14px;
    background: linear-gradient(160deg, #FFFFFF 0%, #F7F8FF 100%);
    border: 1px solid var(--if-border-soft);
    border-radius: 16px;
    box-shadow: var(--if-shadow-sm);
}
.if-social-row { display: flex; gap: 7px; margin-top: 12px; }
.if-social-link {
    flex: 1;
    display: flex; align-items: center; justify-content: center; gap: 5px;
    padding: 8px 2px;
    border-radius: 10px;
    background: #FFFFFF;
    border: 1px solid var(--if-border);
    color: var(--if-text-muted) !important;
    font-size: 0.7rem; font-weight: 700;
    text-decoration: none !important;
    transition: background 0.16s ease, color 0.16s ease, border-color 0.16s ease, transform 0.16s ease, box-shadow 0.16s ease;
}
.if-social-link:hover {
    background: linear-gradient(120deg, #4F46E5, #6D28D9);
    border-color: transparent;
    color: #FFFFFF !important;
    transform: translateY(-1px);
    box-shadow: 0 7px 16px rgba(79, 70, 229, 0.28);
}

.if-footer {
    text-align: center; color: var(--if-text-faint);
    font-size: 0.82rem; font-weight: 550; padding: 8px 0 2px 0;
}

/* Phone */
@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"], .block-container { padding-top: 1.2rem; }
    .if-hero { border-radius: 20px; }
    .if-kpi-value { font-size: 1.5rem; }
    div[data-testid="stMetricValue"] { font-size: 1.3rem !important; }
}

/* Hide Streamlit chrome we don't want */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
[data-testid="stDecoration"] { display: none; }
</style>
"""


def apply_theme() -> None:
    st.markdown(_THEME_CSS, unsafe_allow_html=True)
