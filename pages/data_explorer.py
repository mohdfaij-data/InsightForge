"""Data Table Explorer: search, sort, filter, paginate, download."""
from __future__ import annotations

import streamlit as st

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from core.configuration import MAX_TABLE_DISPLAY_ROWS
from ui.components import page_header
from ui.icons import md

st.set_page_config(page_title="Data Explorer — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

df = state.current_df

page_header("Data Explorer", "explorer", f"{len(df):,} rows · {len(df.columns)} columns")
st.write("")

col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    search = st.text_input("Search (across all columns)", "", icon=md("search"))
with col2:
    columns_to_show = st.multiselect("Columns", list(df.columns), default=list(df.columns))
with col3:
    page_size = st.selectbox("Rows per page", [25, 50, 100, 250], index=1)

view = df[columns_to_show] if columns_to_show else df

if search:
    mask = view.astype(str).apply(lambda row: row.str.contains(search, case=False, na=False, regex=False)).any(axis=1)
    view = view[mask]

sort_col = st.selectbox("Sort by", ["(none)"] + list(view.columns))
if sort_col != "(none)":
    ascending = st.checkbox("Ascending", value=True)
    view = view.sort_values(sort_col, ascending=ascending)

total_rows = len(view)
total_pages = max(1, (total_rows - 1) // page_size + 1)
page = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1)
start, end = (page - 1) * page_size, (page - 1) * page_size + page_size

st.caption(f"Showing rows {start+1}–{min(end, total_rows)} of {total_rows:,} (page {page} of {total_pages})")
st.dataframe(view.iloc[start:end], use_container_width=True, height=500)

st.download_button(
    "Download filtered data (CSV)",
    data=view.to_csv(index=False).encode("utf-8"),
    file_name=f"{state.dataset_name}_filtered.csv",
    mime="text/csv",
    icon=md("download"),
)

with st.expander("Column type indicators"):
    schema_rows = [
        {"Column": c, "Kind": s["kind"], "Semantic": s.get("semantic") or "—", "Nulls %": s["null_pct"]}
        for c, s in state.schema.items()
    ]
    st.dataframe(schema_rows, use_container_width=True)
