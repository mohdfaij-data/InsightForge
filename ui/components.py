"""Reusable Streamlit UI components: cards, KPI tiles, empty states,
error boxes — kept consistent across every page. Uses the Material
Symbols icon system (ui/icons.py) throughout instead of emoji.
"""
from __future__ import annotations

import streamlit as st

from analytics.kpis import format_kpi_value
from ui.icons import span, md, category_span

KPI_ICON_KEY = {
    "Revenue": "revenue", "Profit": "profit", "Profit Margin": "margin", "Orders": "orders",
    "Records": "records", "Customers": "customers_kpi", "Average Order Value": "aov",
    "Units Sold": "orders", "Revenue / Customer": "customers_kpi", "Employees": "employees", "Average Salary": "salary", "Data Quality": "quality",
}


def kpi_card(name: str, value: float, fmt: str, previous: float | None = None, change_pct: float | None = None, sparkline_values: list[float] | None = None) -> None:
    formatted = format_kpi_value(value, fmt)
    icon_html = span(KPI_ICON_KEY.get(name, "chart_bar"), size=15, color="var(--if-accent)")

    delta_html = ""
    if change_pct is not None:
        if change_pct > 0:
            delta_html = (
                f'<div class="if-kpi-delta-up">{span("up", 14)} {change_pct:.1f}%'
                f' <span style="color:var(--if-text-faint); font-weight:500;">vs previous period</span></div>'
            )
        elif change_pct < 0:
            delta_html = (
                f'<div class="if-kpi-delta-down">{span("down", 14)} {abs(change_pct):.1f}%'
                f' <span style="color:var(--if-text-faint); font-weight:500;">vs previous period</span></div>'
            )
        else:
            delta_html = f'<div class="if-kpi-delta-neutral">{span("flat", 14)} flat vs previous period</div>'

    spark_html = ""
    if sparkline_values is not None and len(sparkline_values) >= 2:
        vals = [float(v) for v in sparkline_values]
        lo, hi = min(vals), max(vals)
        span_v = (hi - lo) or 1.0
        pts = " ".join(
            f"{i * 100 / (len(vals) - 1):.1f},{30 - (v - lo) / span_v * 26:.1f}"
            for i, v in enumerate(vals)
        )
        spark_html = (
            '<svg viewBox="0 0 100 32" preserveAspectRatio="none" '
            'style="width:100%; height:34px; margin-top:10px; display:block;">'
            f'<polygon points="0,32 {pts} 100,32" fill="rgba(79,70,229,0.10)"/>'
            f'<polyline points="{pts}" fill="none" stroke="#4F46E5" stroke-width="2.2" '
            'stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/>'
            "</svg>"
        )

    st.markdown(
        f"""
        <div class="if-kpi-card">
            <div class="if-kpi-label">{icon_html} {name}</div>
            <div class="if-kpi-value">{formatted}</div>
            {delta_html}
            {spark_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def quality_dot(score: float) -> str:
    """Small colored status dot (replaces emoji traffic-light indicators)."""
    color = "var(--if-success)" if score >= 90 else "var(--if-warning)" if score >= 70 else "var(--if-danger)"
    return (
        f'<span style="display:inline-block; width:8px; height:8px; border-radius:50%; '
        f'background:{color}; margin-right:6px;"></span>{score:.0f}/100'
    )


def empty_state(title: str, message: str, button_label: str = "Upload Dataset", target_page: str = "pages/upload.py", icon_key: str = "database") -> None:
    """Compact centred card with its actions sitting inside the card —
    no giant empty box, no button hanging off the edge."""
    st.markdown(
        f"""
        <div class="if-empty-state">
            <div class="if-empty-icon-tile">{span(icon_key, 30, "var(--if-accent)")}</div>
            <h3>{title}</h3>
            <p>{message}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    actions = st.container(key="if_empty_actions")
    col1, col2 = actions.columns(2)
    with col1:
        if st.button(button_label, use_container_width=True, type="primary", icon=md("upload"), key="empty_upload"):
            st.switch_page(target_page)
    with col2:
        if st.button("Try Sample Data", use_container_width=True, icon=md("flask"), key="empty_sample"):
            from core.dataset_manager import DatasetManager
            from sample_data.generator import generate_ecommerce
            DatasetManager.load_dataframe(generate_ecommerce(), "E-commerce Sales (Sample)")
            st.switch_page("pages/dashboard.py")


def error_box(title: str, reason: str, suggestions: list[str] | None = None) -> None:
    msg = f"**{title}**\n\n{reason}"
    if suggestions:
        msg += "\n\nTry:\n" + "\n".join(f"- {s}" for s in suggestions)
    st.warning(msg, icon=md("error"))


def section_header(title: str, subtitle: str | None = None, eyebrow: str | None = None, eyebrow_icon: str | None = None) -> None:
    if eyebrow:
        icon_html = span(eyebrow_icon, 13, "var(--if-accent)") if eyebrow_icon else ""
        st.markdown(f'<div class="if-section-eyebrow">{icon_html} {eyebrow}</div>', unsafe_allow_html=True)
    st.markdown(f"### {title}")
    if subtitle:
        st.caption(subtitle)


def page_header(title: str, icon_key: str, subtitle: str | None = None, eyebrow: str | None = None) -> None:
    """Standard premium page header used at the top of every page."""
    if eyebrow:
        st.markdown(f'<div class="if-section-eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div style="display:flex; align-items:center; gap:12px; margin-top:2px;">'
        f'<div style="width:42px; height:42px; border-radius:12px; background:linear-gradient(140deg, rgba(79,70,229,0.12), rgba(124,58,237,0.08)); border:1px solid rgba(79,70,229,0.14); box-shadow:var(--if-shadow-sm); '
        f'display:flex; align-items:center; justify-content:center; flex-shrink:0;">{span(icon_key, 20, "var(--if-accent)")}</div>'
        f'<span style="font-size:1.7rem; font-weight:800; letter-spacing:-0.02em; color:var(--if-text);">{title}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )
    if subtitle:
        st.caption(subtitle)


def confirm_destructive_action(action_label: str, rows_affected: int, key: str) -> bool:
    st.warning(f"This action will affect **{rows_affected}** rows.", icon=md("info"))
    return st.button(f"Continue: {action_label}", key=key, type="primary", icon=md("check"))


def chart_fallback(title: str, reason: str) -> None:
    """Never leave a blank chart area — always explain what's missing."""
    st.markdown(
        f"""
        <div style="border:1px dashed var(--if-border); border-radius:12px; padding:28px 20px;
                    background: var(--if-bg-elevated); text-align:center; min-height: 160px;
                    display:flex; flex-direction:column; align-items:center; justify-content:center; gap:8px;">
            {span("chart_bar", 26, "var(--if-text-faint)")}
            <div style="color: var(--if-text-faint); font-size:0.9rem; font-weight:600;">{title}</div>
            <div style="color: var(--if-text-faint); font-size:0.82rem; max-width: 320px;">{reason}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def insight_mini_card(icon: str, category: str, title: str, narrative: str, evidence: list[str], confidence: str) -> None:
    """Compact card: colored left border by category, confidence badge,
    expandable evidence. `icon` is accepted for backward compatibility but
    the category's Material Symbol is used instead of any emoji passed in.
    """
    border_color = {
        "Opportunity": "var(--if-success)",
        "Growth": "var(--if-success)",
        "Risk": "var(--if-danger)",
        "Decline": "var(--if-danger)",
        "Anomaly": "var(--if-warning)",
        "Observation": "var(--if-accent)",
    }.get(category, "var(--if-accent)")
    conf_color = {"High": "var(--if-success)", "Medium": "var(--if-warning)", "Low": "var(--if-text-faint)"}.get(confidence, "var(--if-text-faint)")

    st.markdown(
        f"""
        <div style="background: var(--if-card); border: 1px solid var(--if-border);
                    border-left: 3px solid {border_color}; border-radius: 12px; padding: 16px 18px;
                    box-shadow: var(--if-shadow-sm);">
            <div style="font-size:0.72rem; font-weight:700; text-transform:uppercase; letter-spacing:0.06em; color:{border_color}; display:flex; align-items:center; gap:6px;">
                {category_span(category, 15, border_color)} {category}
            </div>
            <div style="font-weight:700; font-size:1rem; margin-top:8px; color: var(--if-text);">{title}</div>
            <div style="font-size:0.85rem; color: var(--if-text-muted); margin-top:6px; line-height:1.5;">{narrative}</div>
            <div style="font-size:0.72rem; font-weight:600; color:{conf_color}; margin-top:10px; display:flex; align-items:center; gap:5px;">
                <span style="width:6px; height:6px; border-radius:50%; background:{conf_color}; display:inline-block;"></span>
                {confidence} confidence
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.expander("View evidence"):
        for e in evidence:
            st.write(f"• {e}")


def insight_card(icon: str, category: str, title: str, narrative: str, evidence: list[str], confidence: str) -> None:
    conf_color = {"High": "var(--if-success)", "Medium": "var(--if-warning)", "Low": "var(--if-text-faint)"}.get(confidence, "var(--if-text-faint)")
    with st.container(border=True):
        st.markdown(
            f'<div style="display:flex; align-items:center; gap:8px;">'
            f'{category_span(category, 20, "var(--if-accent)")}'
            f'<span style="font-weight:700; font-size:1.05rem;">{title}</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div style="font-size:0.8rem; color:var(--if-text-faint); margin-top:2px;">'
            f'{category} · <span style="color:{conf_color};">● {confidence} confidence</span></div>',
            unsafe_allow_html=True,
        )
        st.write("")
        st.write(narrative)
        with st.expander("Evidence"):
            for e in evidence:
                st.write(f"• {e}")
