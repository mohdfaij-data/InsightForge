"""Builds Plotly figures for every supported chart type, applying the
InsightForge dark theme consistently.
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
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        font=dict(family="Inter, sans-serif", size=13),
    )
    return fig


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
        plot_df = plot_df.sort_values(x)
        fig = px.line(plot_df, x=x, y=y, color=color, markers=True, **common)
    elif chart_type == "Area":
        plot_df = plot_df.sort_values(x)
        fig = px.area(plot_df, x=x, y=y, color=color, **common)
    elif chart_type == "Pie":
        fig = px.pie(plot_df, names=x, values=y, **common)
    elif chart_type == "Donut":
        fig = px.pie(plot_df, names=x, values=y, hole=0.5, **common)
    elif chart_type == "Scatter":
        fig = px.scatter(plot_df, x=x, y=y, color=color, size=size, **common)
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
        fig = px.imshow(pivot, color_continuous_scale="Blues")
    elif chart_type == "Treemap":
        fig = px.treemap(plot_df, path=[x], values=y, **common)
    elif chart_type == "Funnel":
        plot_df = plot_df.sort_values(y, ascending=False)
        fig = px.funnel(plot_df, x=y, y=x)
    elif chart_type == "Waterfall":
        fig = go.Figure(go.Waterfall(x=plot_df[x], y=plot_df[y]))
    elif chart_type == "Pareto":
        plot_df = plot_df.sort_values(y, ascending=False)
        plot_df["cum_pct"] = plot_df[y].cumsum() / plot_df[y].sum() * 100
        fig = go.Figure()
        fig.add_bar(x=plot_df[x], y=plot_df[y], name=y, marker_color=ACCENT_COLOR)
        fig.add_trace(go.Scatter(x=plot_df[x], y=plot_df["cum_pct"], name="Cumulative %", yaxis="y2", line=dict(color="#F0A020")))
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0, 100], title="Cumulative %"))
    elif chart_type == "Correlation Matrix":
        corr = plot_df.select_dtypes("number").corr()
        fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1)
    else:
        fig = px.bar(plot_df, x=x, y=y, **common)

    return _apply_theme(fig, title)
