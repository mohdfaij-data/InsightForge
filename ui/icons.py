"""Premium icon system for InsightForge — Google Material Symbols
(Outlined), never emoji.

Two ways icons show up in the app:

1. Native Streamlit widgets (buttons, download buttons, alerts, expanders)
   accept the `:material/icon_name:` shortcode directly as their `icon=`
   argument or inline in markdown text. Use `md(key)` for these.

2. Custom HTML components (KPI cards, insight cards, sidebar, badges,
   empty states) render the same icon via an inline <span class="if-icon">
   using the Material Symbols Outlined webfont loaded in ui/theme.py.
   Use `span(key)` for these.

Only icon names confirmed stable in Streamlit's material icon registry
are used for `md()`, so it never raises StreamlitAPIException. `span()`
draws directly from the Google font, so it isn't limited to that registry,
but the same conservative, long-established names are used everywhere for
visual consistency between the two rendering paths.
"""
from __future__ import annotations

ICONS: dict[str, str] = {
    # Brand / navigation
    "brand": "hub",
    "home": "home",
    "dashboard": "dashboard",
    "upload": "upload_file",
    "database": "storage",
    "explorer": "table_chart",
    "profiling": "insights",
    "cleaning": "cleaning_services",
    "transform": "tune",
    "visualize": "bar_chart",
    "ai_insights": "auto_awesome",
    "chat": "forum",
    "statistics": "query_stats",
    "customers_nav": "group",
    "forecasting": "show_chart",
    "anomaly_nav": "warning",
    "reports": "description",

    # Actions
    "refresh": "refresh",
    "export": "download",
    "download": "download",
    "filter": "filter_alt",
    "clear": "close",
    "delete": "delete",
    "search": "search",
    "settings": "tune",
    "undo": "undo",
    "arrow_right": "arrow_forward",
    "link": "open_in_new",
    "play": "play_arrow",
    "add": "add",

    # Status
    "check": "check_circle",
    "error": "error",
    "info": "info",
    "up": "arrow_upward",
    "down": "arrow_downward",
    "flat": "remove",

    # KPI semantics
    "revenue": "payments",
    "profit": "trending_up",
    "margin": "donut_large",
    "orders": "receipt_long",
    "customers_kpi": "group",
    "aov": "shopping_cart",
    "employees": "badge",
    "salary": "account_balance_wallet",
    "quality": "verified",
    "records": "table_rows",

    # AI insight categories
    "opportunity": "rocket_launch",
    "growth": "trending_up",
    "risk": "warning",
    "decline": "trending_down",
    "observation": "lightbulb",
    "anomaly_cat": "search_insights",
    "sparkle": "auto_awesome",

    # Misc data concepts
    "calendar": "calendar_today",
    "category": "category",
    "layers": "layers",
    "target": "track_changes",
    "database_conn": "dns",
    "shuffle": "sync_alt",
    "chart_line": "show_chart",
    "chart_bar": "bar_chart",
    "chart_pie": "pie_chart",
    "chart_scatter": "scatter_chart",
    "grid": "grid_view",
    "flask": "science",
}


def md(key: str) -> str:
    """Return the `:material/xxx:` shortcode for native Streamlit widgets."""
    return f":material/{ICONS.get(key, 'circle')}:"


def span(key: str, size: int = 18, color: str = "currentColor") -> str:
    """Return an inline <span> for embedding inside custom HTML blocks."""
    name = ICONS.get(key, "circle")
    return f'<span class="if-icon" style="font-size:{size}px; color:{color};">{name}</span>'


CATEGORY_ICON_KEY: dict[str, str] = {
    "Opportunity": "opportunity",
    "Growth": "growth",
    "Risk": "risk",
    "Decline": "decline",
    "Observation": "observation",
    "Anomaly": "anomaly_cat",
}


def category_span(category: str, size: int = 18, color: str = "currentColor") -> str:
    return span(CATEGORY_ICON_KEY.get(category, "observation"), size, color)
