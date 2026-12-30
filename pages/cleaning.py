"""Data Cleaning: duplicates, missing values, text/date/numeric cleaning, outliers."""
from __future__ import annotations

import streamlit as st

from core.dataset_manager import DatasetManager
from ui.sidebar import render_sidebar_status
from ui.components import page_header
from ui.icons import span, md
from ui.components import confirm_destructive_action
from data.cleaners import cleaner

st.set_page_config(page_title="Data Cleaning — InsightForge", page_icon="◆", layout="wide")
render_sidebar_status()

state = DatasetManager.require()
if state is None:
    st.stop()

df = state.current_df

page_header("Data Cleaning", "cleaning")
st.write("")

if state.undo_stack:
    if st.button("Undo Last Action", icon=md("refresh")):
        desc = state.undo()
        st.success(f"Undone: {desc}")
        st.rerun()

tabs = st.tabs(["Duplicates", "Missing Values", "Text Cleaning", "Date Cleaning", "Numeric Cleaning", "Outliers", "Cleaning History"])

# --------------------------------------------------------------- Duplicates
with tabs[0]:
    dupe_count = int(df.duplicated().sum())
    st.metric("Duplicate rows found", dupe_count)
    if dupe_count > 0:
        st.dataframe(cleaner.find_duplicates(df).head(50), use_container_width=True)
        keep = st.radio("Keep", ["first", "last"], horizontal=True)
        if confirm_destructive_action("Remove duplicates", dupe_count, "dup_confirm"):
            state.snapshot("before removing duplicates")
            new_df, log = cleaner.remove_duplicates(df, keep=keep)
            DatasetManager.update_current_df(new_df)
            state.log_cleaning(log["action"], log["details"], log["rows_affected"])
            st.success(log["details"])
            st.rerun()
    else:
        st.info("No duplicate rows detected.")

# ----------------------------------------------------------- Missing Values
with tabs[1]:
    summary = cleaner.missing_value_summary(df)
    if len(summary) == 0:
        st.info("No missing values detected.")
    else:
        st.dataframe(summary, use_container_width=True)
        col = st.selectbox("Column to fix", summary["column"].tolist())
        strategies = ["drop_rows", "drop_column", "mean", "median", "mode", "ffill", "bfill", "constant", "group_mean"]
        strategy = st.selectbox("Strategy", strategies)
        constant_val, group_col = None, None
        if strategy == "constant":
            constant_val = st.text_input("Constant value")
        if strategy == "group_mean":
            group_col = st.selectbox("Group by column", [c for c in df.columns if c != col])
        affected = int(df[col].isna().sum())
        if confirm_destructive_action(f"Fill missing values in {col}", affected, "missing_confirm"):
            state.snapshot(f"before filling missing values in {col}")
            try:
                new_df, log = cleaner.handle_missing(df, col, strategy, constant_val, group_col)
                DatasetManager.update_current_df(new_df)
                state.log_cleaning(log["action"], log["details"], log["rows_affected"])
                st.success(log["details"])
                st.rerun()
            except Exception as e:
                st.error(f"Could not apply strategy: {e}")

# ------------------------------------------------------------- Text Cleaning
with tabs[2]:
    text_cols = [c for c, s in state.schema.items() if s["kind"] == "categorical"]
    if not text_cols:
        st.info("No text/categorical columns detected.")
    else:
        col = st.selectbox("Column", text_cols, key="text_col")
        ops = st.multiselect(
            "Operations",
            ["trim", "remove_extra_spaces", "lowercase", "uppercase", "titlecase", "remove_special"],
        )
        if ops and st.button("Apply text cleaning"):
            state.snapshot(f"before text cleaning {col}")
            new_df, log = cleaner.clean_text(df, col, ops)
            DatasetManager.update_current_df(new_df)
            state.log_cleaning(log["action"], log["details"], log["rows_affected"])
            st.success(log["details"])
            st.rerun()

# ------------------------------------------------------------- Date Cleaning
with tabs[3]:
    date_like_cols = list(df.columns)
    col = st.selectbox("Column", date_like_cols, key="date_col")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Convert to date"):
            state.snapshot(f"before converting {col} to date")
            new_df, log = cleaner.convert_to_date(df, col)
            DatasetManager.update_current_df(new_df)
            state.log_cleaning(log["action"], log["details"], log["rows_affected"])
            st.success(log["details"])
            st.rerun()
    with c2:
        part = st.selectbox("Extract part", ["year", "month", "quarter", "weekday"])
        if st.button("Extract"):
            try:
                state.snapshot(f"before extracting {part} from {col}")
                new_df, log = cleaner.extract_date_part(df, col, part)
                DatasetManager.update_current_df(new_df)
                state.log_cleaning(log["action"], log["details"], log["rows_affected"])
                st.success(log["details"])
                st.rerun()
            except Exception as e:
                st.error(str(e))

# ---------------------------------------------------------- Numeric Cleaning
with tabs[4]:
    col = st.selectbox("Column", list(df.columns), key="numeric_clean_col")
    st.caption("Strips currency symbols, thousands separators, and % signs, then converts to a proper number.")
    if st.button("Clean numeric strings"):
        state.snapshot(f"before cleaning numeric strings in {col}")
        new_df, log = cleaner.clean_numeric_strings(df, col)
        DatasetManager.update_current_df(new_df)
        state.log_cleaning(log["action"], log["details"], log["rows_affected"])
        st.success(log["details"])
        st.rerun()

# ----------------------------------------------------------------- Outliers
with tabs[5]:
    numeric_cols = state.numeric_columns()
    if not numeric_cols:
        st.info("No numeric columns detected.")
    else:
        col = st.selectbox("Column", numeric_cols, key="outlier_col")
        method = st.selectbox("Method", ["IQR", "Z-Score", "Modified Z-Score"])
        detector = cleaner.OUTLIER_METHODS[method]
        mask = detector(df[col])
        count = int(mask.sum())
        st.metric("Outliers detected", count)
        if count > 0:
            st.dataframe(df[mask].head(50), use_container_width=True)
            action = st.selectbox("Action", ["keep", "remove", "cap", "winsorize"])
            if st.button("Apply outlier handling"):
                state.snapshot(f"before outlier handling on {col}")
                new_df, log = cleaner.handle_outliers(df, col, method, action)
                DatasetManager.update_current_df(new_df)
                state.log_cleaning(log["action"], log["details"], log["rows_affected"])
                st.success(log["details"])
                st.rerun()

# ------------------------------------------------------------ Cleaning History
with tabs[6]:
    if not state.cleaning_log:
        st.info("No cleaning actions recorded yet.")
    else:
        for i, entry in enumerate(reversed(state.cleaning_log), 1):
            st.write(f"**{len(state.cleaning_log) - i + 1}.** [{entry.timestamp}] {entry.details}")
