"""Builds a single, self-contained, styled HTML report that includes
everything the Executive Dashboard shows: KPIs, every recommended chart
(interactive, not flat images), AI insights, and recommendations — so
it can be opened in any browser or emailed to a stakeholder without
needing InsightForge running.
"""
from __future__ import annotations

from datetime import datetime
from html import escape as _esc
from typing import Any

import pandas as pd

from analytics.kpis import compute_kpis, format_kpi_value
from analytics.chart_intelligence import build_dashboard_recommendations
from analytics.statistics import top_correlated_pairs
from data.profilers.quality_score import compute_quality_score
from visualization.chart_engine import build_chart
from visualization.chart_validator import validate_chart_config
from ai.insight_engine import generate_insights
from ai.recommendations import generate_recommendations
from anomaly.anomaly_engine import run_anomaly_detection, recommend_method
from forecasting.forecasting_engine import run_forecast
from core.schema_detector import get_columns_by_semantic

_CATEGORY_COLOR = {
    "Opportunity": "#059669", "Growth": "#059669",
    "Risk": "#DC2626", "Decline": "#DC2626",
    "Anomaly": "#D97706", "Observation": "#4F46E5",
}


def _chart_div(fig, height: int = 380) -> str:
    fig.update_layout(height=height)
    return fig.to_html(include_plotlyjs=False, full_html=False, config={"displayModeBar": False})


def _kpi_card_html(kpi: dict[str, Any]) -> str:
    formatted = format_kpi_value(kpi["value"], kpi["format"])
    delta_html = ""
    if kpi.get("change_pct") is not None:
        change = kpi["change_pct"]
        color = "#059669" if change > 0 else "#DC2626" if change < 0 else "#64748B"
        arrow = "&#9650;" if change > 0 else "&#9660;" if change < 0 else "&#8212;"
        delta_html = f'<div style="color:{color}; font-weight:600; font-size:13px; margin-top:6px;">{arrow} {abs(change):.1f}% vs previous period</div>'
    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{kpi['name']}</div>
        <div class="kpi-value">{formatted}</div>
        {delta_html}
    </div>
    """


def _insight_card_html(ins) -> str:
    color = _CATEGORY_COLOR.get(ins.category, "#4F46E5")
    evidence_html = "".join(f"<li>{_esc(str(e))}</li>" for e in ins.evidence)
    return f"""
    <div class="insight-card" style="border-left: 3px solid {color};">
        <div class="insight-cat" style="color:{color};">{ins.category.upper()}</div>
        <div class="insight-title">{ins.title}</div>
        <div class="insight-narrative">{ins.narrative}</div>
        <div class="insight-confidence" style="color:{color};">&#9679; {ins.confidence} confidence</div>
        <details><summary>Evidence</summary><ul>{evidence_html}</ul></details>
    </div>
    """


def _recommendation_html(rec) -> str:
    why_html = "".join(f"<li>{_esc(str(w))}</li>" for w in rec.why)
    return f"""
    <div class="rec-card">
        <div class="rec-cat">{rec.category.upper()}</div>
        <div class="rec-title">{rec.title}</div>
        <ul class="rec-why">{why_html}</ul>
        <div class="rec-opportunity"><strong>Expected opportunity:</strong> {rec.expected_opportunity}</div>
    </div>
    """


def build_executive_report_html(
    dataset_name: str,
    df: pd.DataFrame,
    schema: dict[str, dict[str, Any]],
    detected_domain: dict[str, Any],
    include_forecast: bool = True,
    include_anomalies: bool = True,
) -> str:
    quality = compute_quality_score(df, schema)
    kpis = compute_kpis(df, schema)
    recs_charts = build_dashboard_recommendations(df, schema)
    insights = generate_insights(df, schema)
    recommendations = generate_recommendations(df, schema)
    numeric_cols = [c for c, s in schema.items() if s["kind"] == "numeric"]

    kpi_html = "".join(_kpi_card_html(k) for k in kpis) if kpis else '<p class="muted">No standard business KPIs were detected in this dataset.</p>'

    def render_slot(slot_key: str, height: int = 380) -> str:
        rec = recs_charts.get(slot_key)
        if rec is None:
            return '<p class="muted">Not enough data available for this analysis.</p>'
        if rec.chart_type != "Correlation Matrix":
            validation = validate_chart_config(rec.chart_type, schema, rec.x, rec.y)
            if not validation.is_valid:
                return f'<p class="muted">{validation.message}</p>'
        try:
            fig = build_chart(df, rec.chart_type, x=rec.x, y=rec.y, color=rec.color, top_n=rec.top_n, title=rec.title)
            return f'<div class="chart-subtitle">{rec.subtitle}</div>' + _chart_div(fig, height)
        except Exception as e:
            return f'<p class="muted">Chart could not be generated: {e}</p>'

    trend_html = render_slot("trend")
    breakdown_html = render_slot("breakdown")
    distribution_html = render_slot("distribution")
    relationship_html = render_slot("relationship")
    topn_html = render_slot("topn", height=420)
    correlation_html = render_slot("correlation", height=420)

    correlation_note = ""
    corr_rec = recs_charts.get("correlation")
    if corr_rec is not None:
        pairs = top_correlated_pairs(df, numeric_cols, top_n=1)
        if pairs:
            p = pairs[0]
            correlation_note = f'<div class="chart-note">Strongest relationship: <strong>{p["col1"]} &harr; {p["col2"]}</strong> &middot; correlation {p["r"]:.2f} ({p["interpretation"]})</div>'

    insights_html = "".join(_insight_card_html(i) for i in insights[:8]) if insights else '<p class="muted">Not enough signal in this dataset yet for AI insights.</p>'
    recs_html = "".join(_recommendation_html(r) for r in recommendations) if recommendations else '<p class="muted">Not enough detected business structure for recommendations.</p>'

    forecast_section = ""
    if include_forecast:
        date_cols = get_columns_by_semantic(schema, "date")
        if date_cols and numeric_cols:
            metric = (get_columns_by_semantic(schema, "revenue") or get_columns_by_semantic(schema, "profit") or numeric_cols)[0]
            fr = run_forecast(df, date_cols[0], metric, horizon_months=3, model="Exponential Smoothing")
            if fr.available:
                import plotly.graph_objects as go
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=fr.historical.index, y=fr.historical.values, name="Historical", line=dict(color="#4F46E5", width=2.6, shape="spline", smoothing=0.55)))
                fig.add_trace(go.Scatter(x=fr.forecast.index, y=fr.forecast.values, name="Forecast", line=dict(color="#D97706", width=2.6, dash="dash", shape="spline", smoothing=0.55)))
                fig.update_layout(title=f"{metric} — 3 Month Forecast ({fr.model_used})")
                mae_txt = f"{fr.mae:,.1f}" if fr.mae is not None else "N/A"
                forecast_section = f"""
                <h2>Forecast</h2>
                {_chart_div(fig, 380)}
                <div class="chart-note">Model: {fr.model_used} &middot; MAE: {mae_txt}</div>
                """

    anomaly_section = ""
    if include_anomalies and numeric_cols:
        metric = (get_columns_by_semantic(schema, "revenue") or get_columns_by_semantic(schema, "profit") or numeric_cols)[0]
        method = recommend_method(df, metric)
        date_cols = get_columns_by_semantic(schema, "date")
        anomalies = run_anomaly_detection(df, metric, date_cols[0] if date_cols else None, method)
        if anomalies:
            rows_html = "".join(
                f"<tr><td>{a.date or '—'}</td><td>{a.metric}</td><td>{a.actual_value:,.2f}</td>"
                f"<td>{a.expected_low:,.0f}–{a.expected_high:,.0f}</td><td>{a.deviation_pct:+.1f}%</td>"
                f"<td><span class='sev sev-{a.severity.lower()}'>{a.severity}</span></td></tr>"
                for a in anomalies[:10]
            )
            anomaly_section = f"""
            <h2>Anomalies Detected ({len(anomalies)})</h2>
            <table class="anomaly-table">
                <thead><tr><th>Date</th><th>Metric</th><th>Actual</th><th>Expected Range</th><th>Deviation</th><th>Severity</th></tr></thead>
                <tbody>{rows_html}</tbody>
            </table>
            """

    generated_at = datetime.now().strftime("%B %d, %Y at %H:%M")
    domain_line = ""
    if detected_domain.get("confidence", 0) > 0:
        domain_line = f'<span class="badge">{detected_domain.get("domain")} &middot; {detected_domain.get("confidence")}% confidence</span>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>InsightForge Executive Report — {_esc(str(dataset_name))}</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
  :root {{
    --bg: #F5F7FC; --card: #FFFFFF; --border: #E7EDF6; --accent: #4F46E5;
    --text: #0B1220; --text-muted: #475569; --text-faint: #8494AB;
    --success: #059669; --warning: #D97706; --danger: #DC2626;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    background: radial-gradient(1000px 500px at 85% -10%, rgba(124,58,237,0.08), transparent 60%), var(--bg);
    color: var(--text); font-family: 'Inter', -apple-system, sans-serif;
    margin: 0; padding: 0 0 60px 0;
  }}
  .container {{ max-width: 1080px; margin: 0 auto; padding: 48px 32px; }}
  .report-header {{ border-bottom: 1px solid var(--border); padding-bottom: 24px; margin-bottom: 32px; }}
  .eyebrow {{ font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: var(--accent); margin-bottom: 6px; }}
  h1 {{ font-size: 34px; font-weight: 800; letter-spacing: -0.03em; margin: 0 0 8px 0;
        background: linear-gradient(100deg, #0B1220 20%, #4F46E5 75%, #7C3AED 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
  .meta {{ color: var(--text-faint); font-size: 14px; }}
  .badge {{ display:inline-block; margin-top: 10px; padding: 5px 13px; border-radius: 999px; font-size: 12.5px;
            font-weight: 600; border: 1px solid var(--border); background: var(--card); color: var(--text-muted); }}
  h2 {{ font-size: 20px; font-weight: 700; letter-spacing: -0.01em; margin: 40px 0 16px 0; color: var(--text); }}
  .muted {{ color: var(--text-faint); font-size: 14px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; }}
  .kpi-card {{ background: #FFFFFF; border: 1px solid var(--border); box-shadow: 0 1px 3px rgba(15,23,42,0.05);
               border-radius: 16px; padding: 18px 20px; }}
  .kpi-label {{ font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-faint); }}
  .kpi-value {{ font-size: 26px; font-weight: 800; letter-spacing: -0.02em; margin-top: 6px; }}
  .chart-row {{ display: grid; grid-template-columns: 1.4fr 1fr; gap: 18px; margin-bottom: 8px; }}
  .chart-row-even {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin-bottom: 8px; }}
  .chart-box {{ background: #FFFFFF; border: 1px solid var(--border); border-radius: 18px; padding: 18px; box-shadow: 0 1px 3px rgba(15,23,42,0.05); }}
  .chart-subtitle {{ color: var(--text-faint); font-size: 13px; margin-bottom: 8px; }}
  .chart-note {{ color: var(--text-faint); font-size: 13px; margin-top: 10px; }}
  .insight-card {{ background: #FFFFFF; border: 1px solid var(--border); border-radius: 16px; box-shadow: 0 1px 3px rgba(15,23,42,0.05); padding: 16px 18px; margin-bottom: 12px; }}
  .insight-cat {{ font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; }}
  .insight-title {{ font-weight: 700; font-size: 15px; margin-top: 6px; }}
  .insight-narrative {{ font-size: 13.5px; color: var(--text-muted); margin-top: 6px; line-height: 1.55; }}
  .insight-confidence {{ font-size: 11.5px; font-weight: 600; margin-top: 8px; }}
  details {{ margin-top: 8px; font-size: 13px; color: var(--text-muted); }}
  summary {{ cursor: pointer; font-weight: 600; color: var(--text-faint); }}
  .rec-card {{ background: #FFFFFF; border: 1px solid var(--border); border-radius: 16px; box-shadow: 0 1px 3px rgba(15,23,42,0.05); padding: 16px 18px; margin-bottom: 12px; }}
  .rec-cat {{ font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: var(--accent); }}
  .rec-title {{ font-weight: 700; font-size: 15px; margin-top: 6px; }}
  .rec-why {{ font-size: 13.5px; color: var(--text-muted); margin: 8px 0; padding-left: 18px; }}
  .rec-opportunity {{ font-size: 13.5px; color: var(--text-muted); margin-top: 6px; }}
  .anomaly-table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; }}
  .anomaly-table th, .anomaly-table td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid var(--border); }}
  .anomaly-table th {{ color: var(--text-faint); font-weight: 600; text-transform: uppercase; font-size: 11px; letter-spacing: 0.04em; }}
  .sev {{ padding: 3px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 700; }}
  .sev-high {{ background: rgba(220,38,38,0.10); color: var(--danger); }}
  .sev-medium {{ background: rgba(217,119,6,0.12); color: var(--warning); }}
  .sev-low {{ background: rgba(5,150,105,0.12); color: var(--success); }}
  .footer {{ margin-top: 50px; padding-top: 20px; border-top: 1px solid var(--border); color: var(--text-faint); font-size: 12.5px; text-align: center; }}
  @media (max-width: 800px) {{ .chart-row, .chart-row-even {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<div class="container">
  <div class="report-header">
    <div class="eyebrow">InsightForge &middot; Executive Report</div>
    <h1>{_esc(str(dataset_name))}</h1>
    <div class="meta">{len(df):,} rows &middot; {len(df.columns)} columns &middot; Data Quality {quality['overall_score']:.0f}/100 &middot; Generated {generated_at}</div>
    {domain_line}
  </div>

  <h2>Executive KPIs</h2>
  <div class="kpi-grid">{kpi_html}</div>

  <h2>Performance</h2>
  <div class="chart-row">
    <div class="chart-box">{trend_html}</div>
    <div class="chart-box">{breakdown_html}</div>
  </div>

  <h2>Distribution &amp; Relationships</h2>
  <div class="chart-row-even">
    <div class="chart-box">{distribution_html}</div>
    <div class="chart-box">{relationship_html}</div>
  </div>

  <h2>Deep Analysis</h2>
  <div class="chart-box">{topn_html}</div>

  <h2>Correlation Matrix</h2>
  <div class="chart-box">{correlation_html}{correlation_note}</div>

  {forecast_section}
  {anomaly_section}

  <h2>AI Insights</h2>
  {insights_html}

  <h2>AI Recommendations</h2>
  {recs_html}

  <div class="footer">Generated by InsightForge &middot; Forge Data. Discover Insights. &middot; Built by Mohd Faij</div>
</div>
</body>
</html>"""
