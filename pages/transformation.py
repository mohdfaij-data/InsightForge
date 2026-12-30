"""No-code transformation engine UI."""
from __future__ import annotations

import streamlit as st

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import page_header
from ui.icons import span, md
from data.transformers import transformer

st.set_page_config(page_title="Transformation — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

df = state.current_df

page_header("Transformation", "transform")
st.write("")

tabs = st.tabs(["Columns", "Calculated Column", "Conditional Column", "Group & Aggregate", "Sort & Filter", "Binning", "Transformation History"])

# ------------------------------------------------------------------- Columns
with tabs[0]:
    st.markdown("#### Rename Columns")
    col_to_rename = st.selectbox("Column", list(df.columns), key="rename_col")
    new_name = st.text_input("New name", value=col_to_rename)
    if st.button("Rename") and new_name and new_name != col_to_rename:
        new_df, log = transformer.rename_columns(df, {col_to_rename: new_name})
        DatasetManager.update_current_df(new_df)
        state.log_transformation(log["action"], log["details"])
        st.success(log["details"])
        st.rerun()

    st.divider()
    st.markdown("#### Drop Columns")
    to_drop = st.multiselect("Columns to drop", list(df.columns))
    if to_drop and st.button("Drop selected columns"):
        new_df, log = transformer.drop_columns(df, to_drop)
        DatasetManager.update_current_df(new_df)
        state.log_transformation(log["action"], log["details"])
        st.success(log["details"])
        st.rerun()

# --------------------------------------------------------- Calculated Column
with tabs[1]:
    st.markdown("Create a new column from a formula referencing existing columns.")
    st.caption("Example: `Profit / Revenue * 100`")
    new_col_name = st.text_input("New column name", key="calc_name")
    formula = st.text_input("Formula", key="calc_formula", placeholder="Profit / Revenue * 100")
    if st.button("Create column") and new_col_name and formula:
        new_df, log, error = transformer.create_calculated_column(df, new_col_name, formula)
        if error:
            st.error(f"Could not create column: {error}")
        else:
            DatasetManager.update_current_df(new_df)
            state.calculated_columns.append(new_col_name)
            state.log_transformation(log["action"], log["details"])
            st.success(log["details"])
            st.rerun()

# -------------------------------------------------------- Conditional Column
with tabs[2]:
    st.caption("Example condition: `Profit > 0`")
    cond_name = st.text_input("New column name", key="cond_name")
    condition = st.text_input("Condition", key="cond_expr", placeholder="Profit > 0")
    c1, c2 = st.columns(2)
    true_val = c1.text_input("Value if True", "Yes")
    false_val = c2.text_input("Value if False", "No")
    if st.button("Create conditional column") and cond_name and condition:
        new_df, log, error = transformer.conditional_column(df, cond_name, condition, true_val, false_val)
        if error:
            st.error(f"Could not create column: {error}")
        else:
            DatasetManager.update_current_df(new_df)
            state.log_transformation(log["action"], log["details"])
            st.success(log["details"])
            st.rerun()

# -------------------------------------------------------- Group & Aggregate
with tabs[3]:
    group_cols = st.multiselect("Group by", list(df.columns))
    numeric_cols = state.numeric_columns()
    agg_col = st.selectbox("Aggregate column", numeric_cols) if numeric_cols else None
    agg_fn = st.selectbox("Aggregation", ["sum", "mean", "count", "min", "max", "median"])
    if group_cols and agg_col and st.button("Run group & aggregate"):
        try:
            result = transformer.group_and_aggregate(df, group_cols, {agg_col: agg_fn})
            st.session_state["_if_group_result"] = (result, list(group_cols), agg_fn, agg_col)
        except Exception as e:
            st.error(str(e))
    group_result = st.session_state.get("_if_group_result")
    if group_result is not None:
        result, g_cols, g_fn, g_col = group_result
        st.dataframe(result, use_container_width=True)
        if st.button("Use this as the active dataset", type="primary"):
            DatasetManager.update_current_df(result)
            state.log_transformation("Group & Aggregate", f"Grouped by {g_cols}, {g_fn}({g_col})")
            st.session_state.pop("_if_group_result", None)
            st.rerun()

# --------------------------------------------------------------- Sort & Filter
with tabs[4]:
    st.markdown("#### Sort")
    sort_cols = st.multiselect("Sort by columns", list(df.columns), key="sort_cols")
    ascending = st.checkbox("Ascending", value=True, key="sort_asc")
    if sort_cols and st.button("Apply sort"):
        new_df = transformer.sort_dataframe(df, sort_cols, ascending)
        DatasetManager.update_current_df(new_df)
        state.log_transformation("Sort", f"Sorted by {sort_cols} (ascending={ascending})")
        st.rerun()

    st.divider()
    st.markdown("#### Filter (use Smart Filter System on Dashboard for persistent filters)")
    filter_col = st.selectbox("Column", list(df.columns), key="filter_col")
    if state.schema.get(filter_col, {}).get("kind") == "numeric":
        lo, hi = float(df[filter_col].min()), float(df[filter_col].max())
        rng = st.slider("Range", lo, hi, (lo, hi))
        if st.button("Apply numeric filter"):
            state.filters[filter_col] = {"type": "range", "min": rng[0], "max": rng[1]}
            st.success(f"Filter applied on {filter_col}")
    else:
        values = st.multiselect("Values to keep", sorted(df[filter_col].dropna().unique().tolist()))
        if st.button("Apply category filter"):
            state.filters[filter_col] = {"type": "categories", "values": values}
            st.success(f"Filter applied on {filter_col}")

# --------------------------------------------------------------------- Binning
with tabs[5]:
    numeric_cols = state.numeric_columns()
    if numeric_cols:
        col = st.selectbox("Column", numeric_cols, key="bin_col")
        n_bins = st.slider("Number of bins", 2, 20, 5)
        if st.button("Create bins"):
            new_df, log = transformer.bin_column(df, col, n_bins)
            DatasetManager.update_current_df(new_df)
            state.log_transformation(log["action"], log["details"])
            st.success(log["details"])
            st.rerun()
    else:
        st.info("No numeric columns available for binning.")

# --------------------------------------------------------- Transformation History
with tabs[6]:
    if not state.transformation_log:
        st.info("No transformations recorded yet.")
    else:
        for i, entry in enumerate(reversed(state.transformation_log), 1):
            st.write(f"**{len(state.transformation_log) - i + 1}.** [{entry.timestamp}] {entry.details}")
