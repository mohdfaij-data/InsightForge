"""Consistent premium white theme for all Plotly charts.

Charts sit on white cards, so the plot itself is transparent and the
ink/grid/hover colours are tuned for a light surface: soft pearl grids,
ink-navy titles, slate ticks and a white hover card with a soft border.
"""
import plotly.graph_objects as go
import plotly.io as pio

from core.configuration import COLOR_CARD, COLOR_TEXT, COLOR_BORDER, COLOR_ACCENT, COLOR_MUTED

ACCENT_COLOR = COLOR_ACCENT
# A controlled, professional sequence (not rainbow): indigo first, then
# harmonious secondary hues that stay readable on white.
COLOR_SEQUENCE = [
    "#4F46E5",  # indigo (brand)
    "#0EA5A4",  # teal
    "#F59E0B",  # amber
    "#7C3AED",  # violet
    "#0284C7",  # sky
    "#DB2777",  # pink
    "#059669",  # emerald
    "#64748B",  # slate
]

_GRID = "#EDF1F8"
_AXIS_LINE = "#E3E9F4"

_template = go.layout.Template()
_template.layout = go.Layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=COLOR_MUTED, family="Inter, -apple-system, sans-serif", size=12),
    title=dict(
        font=dict(size=15, family="Inter, -apple-system, sans-serif", color=COLOR_TEXT),
        x=0.01,
        xanchor="left",
    ),
    xaxis=dict(
        gridcolor=_GRID,
        zerolinecolor=_AXIS_LINE,
        linecolor=_AXIS_LINE,
        tickfont=dict(color=COLOR_MUTED, size=11.5),
        title=dict(font=dict(color=COLOR_MUTED, size=12)),
        showline=True,
        ticks="outside",
        tickcolor=_AXIS_LINE,
        automargin=True,
    ),
    yaxis=dict(
        gridcolor=_GRID,
        zerolinecolor=_AXIS_LINE,
        linecolor="rgba(0,0,0,0)",
        tickfont=dict(color=COLOR_MUTED, size=11.5),
        title=dict(font=dict(color=COLOR_MUTED, size=12)),
        showline=False,
        automargin=True,
    ),
    colorway=COLOR_SEQUENCE,
    legend=dict(
        bgcolor="rgba(255,255,255,0.85)",
        bordercolor=_AXIS_LINE,
        borderwidth=1,
        font=dict(color=COLOR_MUTED, size=11.5),
        orientation="h",
        yanchor="top",
        y=-0.14,
        xanchor="center",
        x=0.5,
    ),
    hoverlabel=dict(
        bgcolor="#FFFFFF",
        font=dict(color=COLOR_TEXT, family="Inter, -apple-system, sans-serif", size=12.5),
        bordercolor=COLOR_BORDER,
        align="left",
    ),
    hovermode="closest",
    margin=dict(l=12, r=12, t=48, b=12),
    transition=dict(duration=450, easing="cubic-in-out"),
)
# Smooth, rounded defaults per trace type.
_template.data.scatter = [
    go.Scatter(line=dict(width=2.6, shape="spline", smoothing=0.55), marker=dict(size=6, line=dict(width=1.4, color="#FFFFFF")))
]
_template.data.bar = [go.Bar(marker=dict(line=dict(width=0), cornerradius=6), opacity=0.94)]
_template.data.pie = [go.Pie(marker=dict(line=dict(color="#FFFFFF", width=2.5)), textfont=dict(color="#FFFFFF", size=12))]

pio.templates["insightforge_light"] = _template
# Back-compat alias so any older reference still resolves to the white theme.
pio.templates["insightforge_dark"] = _template
PLOTLY_TEMPLATE = "insightforge_light"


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


def sparkline_figure(values, color: str = ACCENT_COLOR, fill_rgba: str = "rgba(79,70,229,0.12)") -> go.Figure:
    """Tiny axis-free smooth line chart for KPI cards."""
    fig = go.Figure(
        go.Scatter(
            y=list(values),
            mode="lines",
            line=dict(color=color, width=2.4, shape="spline", smoothing=0.7),
            fill="tozeroy",
            fillcolor=fill_rgba,
            hoverinfo="skip",
        )
    )
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        height=44,
        margin=dict(l=0, r=0, t=2, b=0),
        xaxis=dict(visible=False, fixedrange=True),
        yaxis=dict(visible=False, fixedrange=True),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig
