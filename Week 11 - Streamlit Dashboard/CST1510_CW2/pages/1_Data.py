"""
pages/1_Data.py - look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

if df.empty:
    st.info("No rows match the search.")
    st.stop()

# Keep only rows whose stargazer count is at or above the selected value.
lowest_stars = float(df["stargazers_count"].min())
highest_stars = float(df["stargazers_count"].max())
minimum_stars = st.slider(
    "Minimum stargazers",
    min_value=lowest_stars,
    max_value=highest_stars,
    value=lowest_stars,
)
df = df[df["stargazers_count"] >= minimum_stars]

sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
conn.close()
