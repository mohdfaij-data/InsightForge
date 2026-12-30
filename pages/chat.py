"""Chat with Data: safe natural-language analyst over the active dataset."""
from __future__ import annotations

import streamlit as st

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import page_header
from ui.icons import span, md
from ai.query_engine import answer_question
from visualization.chart_engine import build_chart
from visualization.chart_validator import validate_chart_config

st.set_page_config(page_title="Chat with Data — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

df = state.filtered_df()
schema = state.schema

page_header("Chat with Data", "chat")
st.write("")
st.caption("Ask a question about your dataset. Answers are computed directly from your data, not guessed.")

if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

with st.expander("Example questions", icon=md("sparkle")):
    st.write("- What was our best-selling category?")
    st.write("- Which region has the highest profit margin?")
    st.write("- Show me revenue growth by month.")
    st.write("- Which customers are most valuable?")
    st.write("- What is the total revenue?")

for _i, turn in enumerate(st.session_state["chat_history"]):
    with st.chat_message(turn["role"]):
        st.markdown(turn["content"])
        if turn.get("evidence"):
            with st.expander("Evidence"):
                for e in turn["evidence"]:
                    st.write(f"• {e}")
        if turn.get("chart"):
            st.plotly_chart(turn["chart"], use_container_width=True, key=f"chat_chart_{_i}")

question = st.chat_input("Ask a question about your data...")
if question:
    st.session_state["chat_history"].append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    result = answer_question(question, df, schema)

    chart = None
    if result.chart_suggestion:
        validation = validate_chart_config(
            result.chart_suggestion["chart_type"], schema,
            result.chart_suggestion.get("x"), result.chart_suggestion.get("y"),
        )
        if validation.is_valid:
            try:
                chart = build_chart(
                    df, result.chart_suggestion["chart_type"],
                    x=result.chart_suggestion.get("x"), y=result.chart_suggestion.get("y"),
                )
            except Exception:
                chart = None

    with st.chat_message("assistant"):
        st.markdown(result.answer)
        if result.evidence:
            with st.expander("Evidence"):
                for e in result.evidence:
                    st.write(f"• {e}")
        if chart:
            st.plotly_chart(chart, use_container_width=True)

    st.session_state["chat_history"].append({
        "role": "assistant", "content": result.answer, "evidence": result.evidence, "chart": chart,
    })
