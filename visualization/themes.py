"""Consistent dark theme for all Plotly charts."""
import plotly.graph_objects as go
import plotly.io as pio

from core.configuration import COLOR_BG, COLOR_CARD, COLOR_TEXT, COLOR_BORDER, COLOR_ACCENT, COLOR_MUTED

ACCENT_COLOR = COLOR_ACCENT
# A controlled, professional sequence (not rainbow): accent blue, then
# muted secondary hues, reserving green/amber/red for success/warn/danger
# semantics elsewhere rather than decorative use.
COLOR_SEQUENCE = ["#5B7CFA", "#22C55E", "#F59E0B", "#8B5CF6", "#06B6D4", "#EC4899", "#94A3B8", "#EF4444"]

_template = go.layout.Template()
_template.layout = go.Layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=COLOR_TEXT, family="Inter, sans-serif", size=12),
    title=dict(font=dict(size=15, family="Inter, sans-serif", color=COLOR_TEXT)),
    xaxis=dict(gridcolor=COLOR_BORDER, zerolinecolor=COLOR_BORDER, linecolor=COLOR_BORDER, tickfont=dict(color=COLOR_MUTED)),
    yaxis=dict(gridcolor=COLOR_BORDER, zerolinecolor=COLOR_BORDER, linecolor=COLOR_BORDER, tickfont=dict(color=COLOR_MUTED)),
    colorway=COLOR_SEQUENCE,
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=COLOR_MUTED)),
    hoverlabel=dict(bgcolor=COLOR_CARD, font=dict(color=COLOR_TEXT, family="Inter, sans-serif"), bordercolor=COLOR_BORDER),
    margin=dict(l=10, r=10, t=40, b=10),
)

pio.templates["insightforge_dark"] = _template
PLOTLY_TEMPLATE = "insightforge_dark"


def compact_number(value: float, prefix: str = "") -> str:
    """1250 -> 1.25K, 1250000 -> 1.25M, 1250000000 -> 1.25B"""
    abs_v = abs(value)
    if abs_v >= 1_000_000_000:
        return f"{prefix}{value/1_000_000_000:.2f}B"
    if abs_v >= 1_000_000:
        return f"{prefix}{value/1_000_000:.2f}M"
    if abs_v >= 1_000:
        return f"{prefix}{value/1_000:.1f}K"
    return f"{prefix}{value:,.0f}"


def sparkline_figure(values, color: str = ACCENT_COLOR, fill_rgba: str = "rgba(91,124,250,0.15)") -> go.Figure:
    """Tiny axis-free line chart for KPI cards."""
    fig = go.Figure(go.Scatter(y=list(values), mode="lines", line=dict(color=color, width=2), fill="tozeroy", fillcolor=fill_rgba))
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        height=40,
        margin=dict(l=0, r=0, t=0, b=0),
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig
