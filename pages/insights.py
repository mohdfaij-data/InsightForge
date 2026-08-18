"""AI Insights & Business Recommendations — grounded, ranked, evidence-based."""
from __future__ import annotations

import streamlit as st

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import page_header
from ui.icons import span, md
from ui.components import insight_card
from ai.insight_engine import generate_insights
from ai.recommendations import generate_recommendations

st.set_page_config(page_title="AI Insights — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

df = state.filtered_df()
schema = state.schema

page_header("AI Insights", "ai_insights")
st.write("")
st.caption("Every insight below is grounded in an actual calculation on your dataset — never fabricated.")

tab_insights, tab_recs = st.tabs([f"{md('search')} Insights", f"{md('opportunity')} Recommendations"])

with tab_insights:
    insights = generate_insights(df, schema)
    if not insights:
        st.info("Not enough structure detected in this dataset (e.g. dates, revenue/profit columns, categories) to generate insights yet. Try the Transformation page to create calculated columns.")
    else:
        category_filter = st.multiselect(
            "Filter by category",
            sorted({i.category for i in insights}),
            default=sorted({i.category for i in insights}),
        )
        for ins in insights:
            if ins.category not in category_filter:
                continue
            insight_card(ins.icon, ins.category, ins.title, ins.narrative, ins.evidence, ins.confidence)

with tab_recs:
    recs = generate_recommendations(df, schema)
    if not recs:
        st.info("Not enough detected business structure to generate recommendations yet.")
    else:
        for rec in recs:
            with st.container(border=True):
                st.markdown(f"#### {rec.category}")
                st.markdown(f"**{rec.title}**")
                st.markdown("**Why:**")
                for w in rec.why:
                    st.write(f"• {w}")
                st.markdown(f"**Expected opportunity:** {rec.expected_opportunity}")
