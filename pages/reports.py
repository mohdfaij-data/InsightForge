"""Export System: full Executive Report (charts + KPIs + insights), a
Markdown summary, and raw dataset export.
"""
from __future__ import annotations

import io
from datetime import datetime

import streamlit as st
import streamlit.components.v1 as components

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import page_header
from ui.icons import span, md
from data.profilers.quality_score import compute_quality_score
from analytics.kpis import compute_kpis, format_kpi_value
from ai.insight_engine import generate_insights
from ai.recommendations import generate_recommendations
from reporting.html_report import build_executive_report_html
from reporting.pdf_report import build_executive_report_pdf

st.set_page_config(page_title="Reports & Export — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

df = state.filtered_df()
schema = state.schema

page_header("Reports & Export", "reports")
st.write("")

tab_exec, tab_data, tab_md = st.tabs([
    f"{md('sparkle')} Executive Report",
    f"{md('export')} Data Export",
    f"{md('description')} Markdown Summary",
])

# ==================================================================== EXECUTIVE REPORT
with tab_exec:
    st.markdown("#### Executive Report")
    st.caption(
        "A complete report — every KPI, chart, AI insight, and recommendation the Dashboard shows. "
        "Download the PDF to share or print, or the interactive HTML to explore charts in any browser."
    )

    c1, c2 = st.columns(2)
    with c1:
        include_forecast = st.checkbox("Include forecast", value=True)
    with c2:
        include_anomalies = st.checkbox("Include anomaly detection", value=True)

    if st.button("Generate Executive Report", type="primary", icon=md("sparkle")):
        with st.spinner("Building report — computing KPIs, charts, and AI insights..."):
            html = build_executive_report_html(
                state.dataset_name, df, schema, state.detected_domain,
                include_forecast=include_forecast, include_anomalies=include_anomalies,
            )
            try:
                pdf_bytes = build_executive_report_pdf(
                    state.dataset_name, df, schema, state.detected_domain,
                )
            except Exception:
                pdf_bytes = None
        st.session_state["_if_exec_report_html"] = html
        st.session_state["_if_exec_report_pdf"] = pdf_bytes
        st.success("Report generated.", icon=md("check"))

    html = st.session_state.get("_if_exec_report_html")
    pdf_bytes = st.session_state.get("_if_exec_report_pdf")
    if html:
        d1, d2 = st.columns(2)
        with d1:
            if pdf_bytes:
                st.download_button(
                    "Download Executive Report (PDF)",
                    data=pdf_bytes,
                    file_name=f"{state.dataset_name}_executive_report.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True,
                    icon=md("download"),
                )
        with d2:
            st.download_button(
                "Download Interactive Report (HTML)",
                data=html.encode("utf-8"),
                file_name=f"{state.dataset_name}_executive_report.html",
                mime="text/html",
                use_container_width=True,
                icon=md("download"),
            )
        st.caption("Preview below — the downloaded file is fully interactive (hover, zoom, pan) when opened in a browser.")
        with st.container(border=True):
            components.html(html, height=700, scrolling=True)
    else:
        st.info("Click \"Generate Executive Report\" to build the full report for the current dataset and filters.", icon=md("info"))

# ==================================================================== DATA EXPORT
with tab_data:
    st.markdown("#### Export Dataset")
    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            "Download cleaned dataset (CSV)",
            data=state.current_df.to_csv(index=False).encode("utf-8"),
            file_name=f"{state.dataset_name}_cleaned.csv",
            icon=md("download"),
        )
    with c2:
        excel_buffer = io.BytesIO()
        state.current_df.to_excel(excel_buffer, index=False, engine="openpyxl")
        st.download_button(
            "Download cleaned dataset (Excel)",
            data=excel_buffer.getvalue(),
            file_name=f"{state.dataset_name}_cleaned.xlsx",
            icon=md("download"),
        )

    st.download_button(
        "Download filtered dataset (CSV)",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=f"{state.dataset_name}_filtered.csv",
        icon=md("download"),
    )
    st.download_button(
        "Download as JSON",
        data=df.to_json(orient="records", date_format="iso"),
        file_name=f"{state.dataset_name}.json",
        mime="application/json",
        icon=md("download"),
    )

# ==================================================================== MARKDOWN SUMMARY
with tab_md:
    st.markdown("#### Business Analytics Report (Markdown)")
    st.caption("A lightweight text summary — useful for pasting into docs, tickets, or chat.")

    quality = compute_quality_score(df, schema)
    kpis = compute_kpis(df, schema)
    insights = generate_insights(df, schema)
    recs = generate_recommendations(df, schema)

    report_lines = [
        f"# Business Analytics Report — {state.dataset_name}",
        f"_Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}_",
        "",
        "## 1. Executive Summary",
        f"- Dataset: {state.dataset_name}",
        f"- Rows: {len(df):,} · Columns: {len(df.columns)}",
        f"- Data Quality Score: {quality['overall_score']:.0f}/100",
        f"- Detected Domain: {state.detected_domain.get('domain')} ({state.detected_domain.get('confidence')}% confidence)",
        "",
        "## 2. Dataset Overview",
        f"- Missing values: {int(df.isna().sum().sum()):,}",
        f"- Duplicate rows: {int(df.duplicated().sum()):,}",
        "",
        "## 3. Key Performance Indicators",
    ]
    for k in kpis:
        report_lines.append(f"- **{k['name']}**: {format_kpi_value(k['value'], k['format'])}" + (f" ({k['change_pct']:+.1f}% vs previous period)" if k.get("change_pct") is not None else ""))

    report_lines += ["", "## 4. Key Insights"]
    for ins in insights[:8]:
        report_lines.append(f"### [{ins.category}] {ins.title}")
        report_lines.append(ins.narrative)
        report_lines.append(f"_Confidence: {ins.confidence}_")
        report_lines.append("")

    report_lines += ["## 5. AI Recommendations"]
    for rec in recs:
        report_lines.append(f"### [{rec.category}] {rec.title}")
        for w in rec.why:
            report_lines.append(f"- {w}")
        report_lines.append(f"**Expected opportunity:** {rec.expected_opportunity}")
        report_lines.append("")

    report_text = "\n".join(report_lines)
    st.markdown(report_text)

    st.download_button(
        "Download Full Report (Markdown)",
        data=report_text.encode("utf-8"),
        file_name=f"{state.dataset_name}_business_report.md",
        mime="text/markdown",
        icon=md("download"),
    )
