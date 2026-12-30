"""Premium white PDF executive report for InsightForge.

A print/share-ready companion to the interactive HTML report: cover header,
KPI cards, data-quality bar, a top-performers bar chart drawn natively
(no image dependencies), grounded AI insights and recommendations.
Every number is computed from the dataset — nothing is invented.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

import pandas as pd
from fpdf import FPDF

from analytics.kpis import compute_kpis, format_kpi_value
from ai.insight_engine import generate_insights
from ai.recommendations import generate_recommendations
from core.schema_detector import get_columns_by_semantic
from data.profilers.quality_score import compute_quality_score

# Palette (matches ui/theme.py)
INK = (11, 18, 32)
MUTED = (71, 85, 105)
FAINT = (132, 148, 171)
ACCENT = (79, 70, 229)
VIOLET = (124, 58, 237)
TEAL = (14, 165, 164)
BORDER = (227, 233, 244)
PEARL = (245, 247, 252)
WHITE = (255, 255, 255)
SUCCESS = (5, 150, 105)
DANGER = (220, 38, 38)
WARNING = (217, 119, 6)

_CATEGORY_COLOR = {
    "Opportunity": SUCCESS, "Growth": SUCCESS,
    "Risk": DANGER, "Decline": DANGER,
    "Anomaly": WARNING, "Observation": ACCENT,
}


def _clean(text: Any) -> str:
    """Core PDF fonts are latin-1; map common symbols to safe equivalents."""
    s = str(text)
    for a, b in (("—", "-"), ("–", "-"), ("·", "|"), ("•", "-"), ("₹", "Rs. "),
                 ("↔", "<->"), ("▲", "+"), ("▼", "-"), ("✓", "OK"), ("’", "'"),
                 ("“", '"'), ("”", '"')):
        s = s.replace(a, b)
    return s.encode("latin-1", "replace").decode("latin-1")


class _Report(FPDF):
    def footer(self) -> None:
        self.set_y(-14)
        self.set_font("helvetica", "", 8)
        self.set_text_color(*FAINT)
        self.cell(0, 6, _clean("InsightForge  |  Forge Data. Discover Insights.  |  Built by Mohd Faij"), align="L")
        self.cell(0, 6, f"Page {self.page_no()}/{{nb}}", align="R")



def _rrect(pdf: _Report, x: float, y: float, w: float, h: float, r: float, style: str = "F") -> None:
    """Rounded rectangle across fpdf2 versions."""
    try:
        pdf.rect(x, y, w, h, style=style, round_corners=True, corner_radius=r)
    except TypeError:
        pdf.rect(x, y, w, h, style=style)

def _section(pdf: _Report, eyebrow: str, title: str) -> None:
    if pdf.get_y() > 248:
        pdf.add_page()
    pdf.ln(6)
    pdf.set_font("helvetica", "B", 8)
    pdf.set_text_color(*ACCENT)
    pdf.cell(0, 5, _clean(eyebrow.upper()), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "B", 16)
    pdf.set_text_color(*INK)
    pdf.cell(0, 8, _clean(title), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)


def _top_breakdown(df: pd.DataFrame, schema: dict) -> tuple[str, str, pd.Series] | None:
    cats = [c for c, s in schema.items()
            if s["kind"] == "categorical" and 1 < s.get("unique_count", 0) <= 50]
    metric = (get_columns_by_semantic(schema, "revenue")
              or get_columns_by_semantic(schema, "profit")
              or [c for c, s in schema.items() if s["kind"] == "numeric"])
    if not cats or not metric:
        return None
    cat, met = cats[0], metric[0]
    try:
        series = df.groupby(cat)[met].sum().sort_values(ascending=False).head(8)
    except Exception:
        return None
    series = series[series.notna()]
    if len(series) < 2:
        return None
    return cat, met, series


def build_executive_report_pdf(
    dataset_name: str,
    df: pd.DataFrame,
    schema: dict[str, dict[str, Any]],
    detected_domain: dict[str, Any],
) -> bytes:
    quality = compute_quality_score(df, schema)
    kpis = compute_kpis(df, schema)
    insights = generate_insights(df, schema)
    recommendations = generate_recommendations(df, schema)

    pdf = _Report(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(16, 14, 16)
    pdf.add_page()
    page_w = pdf.w - 32  # usable width

    # ---------------------------------------------------------- Cover header
    pdf.set_fill_color(*PEARL)
    pdf.set_draw_color(*BORDER)
    _rrect(pdf, 16, 14, page_w, 46, 4, style="DF")
    # accent bar
    pdf.set_fill_color(*ACCENT)
    _rrect(pdf, 16, 14, 3.2, 46, 1.2, style="F")
    pdf.set_xy(25, 20)
    pdf.set_font("helvetica", "B", 8)
    pdf.set_text_color(*ACCENT)
    pdf.cell(0, 5, "INSIGHTFORGE  |  EXECUTIVE REPORT", new_x="LMARGIN", new_y="NEXT")
    pdf.set_x(25)
    pdf.set_font("helvetica", "B", 24)
    pdf.set_text_color(*INK)
    pdf.multi_cell(page_w - 18, 10, _clean(dataset_name))
    pdf.set_x(25)
    pdf.set_font("helvetica", "", 10.5)
    pdf.set_text_color(*MUTED)
    domain = ""
    if detected_domain.get("confidence", 0) > 0:
        domain = f"  |  {detected_domain.get('domain')} ({detected_domain.get('confidence')}% confidence)"
    pdf.multi_cell(
        page_w - 18, 6,
        _clean(f"{len(df):,} rows  |  {len(df.columns)} columns  |  "
               f"Data quality {quality['overall_score']:.0f}/100{domain}"),
    )
    pdf.set_x(25)
    pdf.set_font("helvetica", "", 9)
    pdf.set_text_color(*FAINT)
    pdf.cell(0, 6, _clean(f"Generated {datetime.now().strftime('%B %d, %Y at %H:%M')}"),
             new_x="LMARGIN", new_y="NEXT")
    pdf.set_y(66)

    # ---------------------------------------------------------- KPIs
    _section(pdf, "Performance", "Executive KPIs")
    if kpis:
        shown = kpis[:8]
        cols = 4 if len(shown) > 3 else max(len(shown), 1)
        card_w = (page_w - (cols - 1) * 4) / cols
        card_h = 26
        for i, kpi in enumerate(shown):
            if i % cols == 0:
                if i:
                    pdf.ln(card_h + 4)
                row_y = pdf.get_y()
                if row_y + card_h > 272:
                    pdf.add_page()
                    row_y = pdf.get_y()
            x = 16 + (i % cols) * (card_w + 4)
            pdf.set_fill_color(*WHITE)
            pdf.set_draw_color(*BORDER)
            _rrect(pdf, x, row_y, card_w, card_h, 3, style="DF")
            pdf.set_xy(x + 4, row_y + 3.5)
            pdf.set_font("helvetica", "B", 7.5)
            pdf.set_text_color(*FAINT)
            pdf.cell(card_w - 8, 4, _clean(kpi["name"].upper())[:26])
            pdf.set_xy(x + 4, row_y + 8.5)
            pdf.set_font("helvetica", "B", 16)
            pdf.set_text_color(*INK)
            pdf.cell(card_w - 8, 8, _clean(format_kpi_value(kpi["value"], kpi["format"])))
            if kpi.get("change_pct") is not None:
                change = kpi["change_pct"]
                pdf.set_xy(x + 4, row_y + 18)
                pdf.set_font("helvetica", "B", 8)
                pdf.set_text_color(*(SUCCESS if change > 0 else DANGER if change < 0 else FAINT))
                arrow = "+" if change > 0 else "-" if change < 0 else ""
                pdf.cell(card_w - 8, 5, _clean(f"{arrow}{abs(change):.1f}% vs prev. period"))
        pdf.set_y(pdf.get_y() + card_h + 2)
    else:
        pdf.set_font("helvetica", "", 10.5)
        pdf.set_text_color(*MUTED)
        pdf.set_x(16)
        pdf.multi_cell(0, 6, "No standard business KPIs were detected in this dataset.")

    # ---------------------------------------------------------- Data quality
    _section(pdf, "Trust", "Data Quality")
    score = max(0.0, min(100.0, float(quality["overall_score"])))
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(*INK)
    pdf.cell(24, 7, f"{score:.0f}/100")
    bar_x, bar_y, bar_w = 42, pdf.get_y() + 1.5, page_w - 26
    pdf.set_fill_color(232, 236, 246)
    _rrect(pdf, bar_x, bar_y, bar_w, 4.5, 2.2, style="F")
    pdf.set_fill_color(*(SUCCESS if score >= 85 else ACCENT if score >= 65 else WARNING))
    if score > 0:
        _rrect(pdf, bar_x, bar_y, max(bar_w * score / 100, 5), 4.5, 2.2, style="F")
    pdf.ln(10)
    dims = quality.get("dimensions", {})
    if dims:
        pdf.set_font("helvetica", "", 10)
        pdf.set_text_color(*MUTED)
        pdf.set_x(16)
        pdf.multi_cell(0, 6, _clean(
            "  |  ".join(f"{k.replace('_', ' ').title()}: {v:.0f}%" for k, v in dims.items())
        ))
    for _symbol, text in quality.get("findings", [])[:5]:
        pdf.set_font("helvetica", "", 10)
        pdf.set_text_color(*MUTED)
        pdf.set_x(16)
        pdf.multi_cell(0, 5.5, _clean(f"-  {text}"), align="L")

    # ---------------------------------------------------------- Top performers chart
    breakdown = _top_breakdown(df, schema)
    if breakdown:
        cat, met, series = breakdown
        _section(pdf, "Breakdown", f"Top {cat} by {met}")
        max_val = float(series.max()) or 1.0
        label_w, value_w = 52, 30
        track_w = page_w - label_w - value_w
        colors = [ACCENT, VIOLET, TEAL, (2, 132, 199), (219, 39, 119),
                  (5, 150, 105), (217, 119, 6), (100, 116, 139)]
        for i, (label, value) in enumerate(series.items()):
            if pdf.get_y() > 266:
                pdf.add_page()
            y = pdf.get_y()
            pdf.set_xy(16, y)
            pdf.set_font("helvetica", "", 9.5)
            pdf.set_text_color(*MUTED)
            pdf.cell(label_w, 7, _clean(str(label))[:30])
            pdf.set_fill_color(238, 242, 255)
            _rrect(pdf, 16 + label_w, y + 1, track_w, 5, 2.4, style="F")
            w = max(track_w * float(value) / max_val, 3) if value > 0 else 3
            pdf.set_fill_color(*colors[i % len(colors)])
            _rrect(pdf, 16 + label_w, y + 1, w, 5, 2.4, style="F")
            pdf.set_xy(16 + label_w + track_w + 3, y)
            pdf.set_font("helvetica", "B", 9.5)
            pdf.set_text_color(*INK)
            pdf.cell(value_w - 3, 7, _clean(f"{float(value):,.0f}"), align="R")
            pdf.set_y(y + 8.5)

    # ---------------------------------------------------------- Insights
    _section(pdf, "Intelligence", "AI Insights")
    if insights:
        for ins in insights[:8]:
            if pdf.get_y() > 238:
                pdf.add_page()
            color = _CATEGORY_COLOR.get(ins.category, ACCENT)
            y = pdf.get_y()
            pdf.set_fill_color(*color)
            _rrect(pdf, 16, y + 1, 1.6, 12, 0.8, style="F")
            pdf.set_xy(21, y)
            pdf.set_font("helvetica", "B", 8)
            pdf.set_text_color(*color)
            pdf.cell(0, 4.5, _clean(f"{ins.category.upper()}  |  {ins.confidence} confidence"),
                     new_x="LMARGIN", new_y="NEXT")
            pdf.set_x(21)
            pdf.set_font("helvetica", "B", 11.5)
            pdf.set_text_color(*INK)
            pdf.multi_cell(page_w - 5, 6, _clean(ins.title))
            pdf.set_x(21)
            pdf.set_font("helvetica", "", 10)
            pdf.set_text_color(*MUTED)
            pdf.multi_cell(page_w - 5, 5.5, _clean(ins.narrative), align="L")
            pdf.ln(4)
    else:
        pdf.set_font("helvetica", "", 10.5)
        pdf.set_text_color(*MUTED)
        pdf.set_x(16)
        pdf.multi_cell(0, 6, "Not enough signal in this dataset yet for AI insights.")

    # ---------------------------------------------------------- Recommendations
    _section(pdf, "Next steps", "Recommendations")
    if recommendations:
        for rec in recommendations[:6]:
            if pdf.get_y() > 240:
                pdf.add_page()
            pdf.set_font("helvetica", "B", 8)
            pdf.set_text_color(*ACCENT)
            pdf.cell(0, 4.5, _clean(rec.category.upper()), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("helvetica", "B", 11.5)
            pdf.set_text_color(*INK)
            pdf.set_x(16)
            pdf.multi_cell(0, 6, _clean(rec.title))
            pdf.set_font("helvetica", "", 10)
            pdf.set_text_color(*MUTED)
            for why in rec.why:
                pdf.set_x(16)
                pdf.multi_cell(0, 5.5, _clean(f"-  {why}"), align="L")
            pdf.set_font("helvetica", "B", 10)
            pdf.set_text_color(*INK)
            pdf.set_x(16)
            pdf.multi_cell(0, 5.5, _clean(f"Expected opportunity: {rec.expected_opportunity}"), align="L")
            pdf.ln(4)
    else:
        pdf.set_font("helvetica", "", 10.5)
        pdf.set_text_color(*MUTED)
        pdf.set_x(16)
        pdf.multi_cell(0, 6, "Not enough detected business structure for recommendations.")

    return bytes(pdf.output())
