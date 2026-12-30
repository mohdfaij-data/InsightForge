"""Builds Plotly figures for every supported chart type, applying the
InsightForge premium white theme consistently.
"""
from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from visualization.themes import PLOTLY_TEMPLATE, ACCENT_COLOR, COLOR_SEQUENCE


def _apply_theme(fig: go.Figure, title: str | None = None) -> go.Figure:
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        title=title or "",
        margin=dict(l=40, r=20, t=50, b=40),
        legend=dict(bgcolor="rgba(255,255,255,0.85)"),
        font=dict(family="Inter, -apple-system, sans-serif", size=12.5),
        hovermode="closest",
    )
    return fig



def _aggregate_time_series(plot_df: pd.DataFrame, x: str, y: str, color: str | None, agg: str) -> pd.DataFrame:
    """Bucket a raw date series into clean periods so trend charts read as a
    smooth story instead of thousands of daily spikes. Monthly for long
    ranges, weekly for medium, daily only when the range is short."""
    dates = pd.to_datetime(plot_df[x], errors="coerce")
    if dates.notna().mean() < 0.8:
        return plot_df.sort_values(x)
    tmp = plot_df.assign(**{x: dates}).dropna(subset=[x])
    span_days = max((tmp[x].max() - tmp[x].min()).days, 1)
    if span_days > 370:
        freq = "ME"
    elif span_days > 120:
        freq = "W-MON"
    elif len(tmp) > 400:
        freq = "D"
    else:
        return tmp.sort_values(x)
    tmp = tmp.assign(**{x: tmp[x].dt.to_period("M" if freq == "ME" else "W" if freq.startswith("W") else "D").dt.to_timestamp()})
    group_cols = [x] + ([color] if color and color != x else [])
    return tmp.groupby(group_cols, dropna=False, as_index=False)[y].agg(agg).sort_values(x)

def build_chart(
    df: pd.DataFrame,
    chart_type: str,
    x: str | None = None,
    y: str | None = None,
    color: str | None = None,
    size: str | None = None,
    agg: str = "sum",
    top_n: int | None = None,
    title: str | None = None,
) -> go.Figure:
    plot_df = df.copy()

    # Aggregate for categorical bar-like charts when there are duplicate x values
    if chart_type in ("Bar", "Column", "Pie", "Donut", "Treemap", "Funnel", "Waterfall", "Pareto") and x and y:
        group_cols = [x] + ([color] if color and color != x else [])
        plot_df = plot_df.groupby(group_cols, dropna=False, as_index=False)[y].agg(agg)
        if top_n:
            plot_df = plot_df.sort_values(y, ascending=False).head(top_n)

    common = dict(color_discrete_sequence=COLOR_SEQUENCE)

    if chart_type in ("Bar", "Column"):
        fig = px.bar(plot_df, x=x, y=y, color=color, **common)
    elif chart_type == "Line":
        plot_df = _aggregate_time_series(plot_df, x, y, color, agg) if x and y else plot_df
        fig = px.line(plot_df, x=x, y=y, color=color, markers=True, **common)
    elif chart_type == "Area":
        plot_df = _aggregate_time_series(plot_df, x, y, color, agg) if x and y else plot_df
        fig = px.area(plot_df, x=x, y=y, color=color, **common)
        fig.update_traces(fillcolor="rgba(79,70,229,0.12)")
    elif chart_type == "Pie":
        fig = px.pie(plot_df, names=x, values=y, **common)
        fig.update_traces(textposition="inside", textinfo="percent+label")
        fig.update_layout(showlegend=False)
    elif chart_type == "Donut":
        fig = px.pie(plot_df, names=x, values=y, hole=0.58, **common)
        fig.update_traces(textposition="inside", textinfo="percent+label")
        fig.update_layout(showlegend=False)
    elif chart_type == "Scatter":
        fig = px.scatter(plot_df, x=x, y=y, color=color, size=size, opacity=0.72, **common)
    elif chart_type == "Bubble":
        fig = px.scatter(plot_df, x=x, y=y, size=size or y, color=color, **common)
    elif chart_type == "Histogram":
        fig = px.histogram(plot_df, x=x, color=color, **common)
    elif chart_type == "Box":
        fig = px.box(plot_df, x=x, y=y, color=color, **common)
    elif chart_type == "Violin":
        fig = px.violin(plot_df, x=x, y=y, color=color, box=True, **common)
    elif chart_type == "Heatmap":
        pivot = plot_df.pivot_table(index=x, columns=color or y, aggfunc="size", fill_value=0)
        fig = px.imshow(pivot, color_continuous_scale=[[0, "#EEF2FF"], [0.5, "#818CF8"], [1, "#4338CA"]])
    elif chart_type == "Treemap":
        fig = px.treemap(plot_df, path=[x], values=y, **common)
    elif chart_type == "Funnel":
        plot_df = plot_df.sort_values(y, ascending=False)
        fig = px.funnel(plot_df, x=y, y=x)
    elif chart_type == "Waterfall":
        fig = go.Figure(go.Waterfall(x=plot_df[x], y=plot_df[y], increasing=dict(marker=dict(color="#059669")), decreasing=dict(marker=dict(color="#DC2626")), totals=dict(marker=dict(color=ACCENT_COLOR)), connector=dict(line=dict(color="#CBD5E6"))))
    elif chart_type == "Pareto":
        plot_df = plot_df.sort_values(y, ascending=False)
        plot_df["cum_pct"] = plot_df[y].cumsum() / plot_df[y].sum() * 100
        fig = go.Figure()
        fig.add_bar(x=plot_df[x], y=plot_df[y], name=y, marker_color=ACCENT_COLOR)
        fig.add_trace(go.Scatter(x=plot_df[x], y=plot_df["cum_pct"], name="Cumulative %", yaxis="y2", line=dict(color="#D97706", width=2.6, shape="spline", smoothing=0.5)))
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0, 100], title="Cumulative %"))
    elif chart_type == "Correlation Matrix":
        corr = plot_df.select_dtypes("number").corr()
        fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1)
    else:
        fig = px.bar(plot_df, x=x, y=y, **common)

    return _apply_theme(fig, title)
