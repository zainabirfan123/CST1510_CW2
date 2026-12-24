"""
pages/1_Data.py - look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login
from app_model.ui import apply_theme, dataset_category_selector, page_header

st.set_page_config(page_title="Data", layout="wide")
apply_theme()
require_login()

page_header("Explore your data", "Search, sort, and inspect records in the selected dataset.", "DATA")
conn = connect_database()
category = dataset_category_selector(conn, st.session_state["user_id"])

try:
    df = get_all_records(conn, category)
except Exception:
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn, category))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text, category)

if df.empty:
    st.info("No rows match the search.")
    st.stop()

sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn, category)} rows")
st.dataframe(df, hide_index=True)
conn.close()
