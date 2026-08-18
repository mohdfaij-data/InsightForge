"""Customer Analytics: overview + RFM segmentation, activated only when
customer-related fields are detected.
"""
from __future__ import annotations

import streamlit as st
import plotly.express as px

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import page_header
from ui.icons import span, md
from core.schema_detector import get_columns_by_semantic
from customer.rfm import compute_rfm, segment_customers, SEGMENT_RECOMMENDATIONS
from visualization.themes import PLOTLY_TEMPLATE, COLOR_SEQUENCE

st.set_page_config(page_title="Customer Analytics — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

df = state.filtered_df()
schema = state.schema

page_header("Customer Analytics", "customers_nav")
st.write("")

customer_cols = get_columns_by_semantic(schema, "customer")
date_cols = get_columns_by_semantic(schema, "date")
revenue_cols = get_columns_by_semantic(schema, "revenue")
order_cols = get_columns_by_semantic(schema, "order_id")

if not customer_cols:
    st.info("No customer identifier column was detected in this dataset. Customer Analytics activates automatically when a customer ID field is present.")
    st.stop()

customer_col = customer_cols[0]

st.markdown("#### Customer Overview")
cols = st.columns(4)
cols[0].metric("Total Customers", f"{df[customer_col].nunique():,}")
if order_cols:
    orders_per_customer = df.groupby(customer_col)[order_cols[0]].nunique()
    cols[1].metric("Returning Customers", f"{(orders_per_customer > 1).sum():,}")
    cols[2].metric("New Customers", f"{(orders_per_customer == 1).sum():,}")
if revenue_cols:
    rev_per_customer = df.groupby(customer_col)[revenue_cols[0]].sum()
    cols[3].metric("Avg Revenue / Customer", f"${rev_per_customer.mean():,.0f}")

st.divider()

if not date_cols or not revenue_cols:
    st.warning("RFM analysis requires a date column and a revenue/monetary column, neither of which was fully detected.")
    st.stop()

st.markdown("#### RFM Segmentation")
rfm = compute_rfm(df, customer_col, date_cols[0], revenue_cols[0], order_cols[0] if order_cols else None)
if len(rfm) == 0:
    st.info("Not enough valid date/customer data to compute RFM.")
    st.stop()

segmented = segment_customers(rfm)

seg_counts = segmented["segment"].value_counts().reset_index()
seg_counts.columns = ["Segment", "Count"]

c1, c2 = st.columns([1, 1])
with c1:
    fig = px.pie(seg_counts, names="Segment", values="Count", template=PLOTLY_TEMPLATE, color_discrete_sequence=COLOR_SEQUENCE, hole=0.4)
    fig.update_layout(title="Segment Distribution")
    st.plotly_chart(fig, use_container_width=True)
with c2:
    st.markdown("**Segment recommendations**")
    for seg in seg_counts["Segment"]:
        st.write(f"**{seg}**: {SEGMENT_RECOMMENDATIONS.get(seg, '')}")

st.markdown("#### Customer Detail Table")
st.dataframe(segmented.sort_values("RFM_score", ascending=False), use_container_width=True, height=400)

st.download_button(
    "Download RFM segments (CSV)",
    data=segmented.to_csv(index=False).encode("utf-8"),
    file_name="rfm_segments.csv",
    icon=md("download"),
)
