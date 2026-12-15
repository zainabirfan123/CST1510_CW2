"""
pages/1_Data.py - look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import CATEGORY_OPTIONS, count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()
category = st.sidebar.radio("Dataset category", CATEGORY_OPTIONS, key="dataset_category")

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
