"""
pages/2_Dashboard.py - numbers and charts about the data.

# Question: Which category has the highest average selected measure?
"""

import streamlit as st

from app_model.db import connect_database
from app_model.preferences import CHART_TYPES, get_user_preferences
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.ui import apply_theme, dataset_category_selector, page_header

st.set_page_config(page_title="Dashboard", layout="wide")
apply_theme()
require_login()

page_header(
    "Dataset dashboard",
    "Get a quick overview, compare groups, and spot patterns in your data.",
    "INSIGHTS",
)
conn = connect_database()
preferences = get_user_preferences(conn, st.session_state["user_id"])
dataset_category = dataset_category_selector(conn, st.session_state["user_id"])
df = get_all_records(conn, dataset_category)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)
aggregation = st.sidebar.selectbox(
    "Measure calculation",
    ("Average", "Sum", "Maximum", "Minimum"),
)
if "dashboard_chart_type" not in st.session_state:
    st.session_state["dashboard_chart_type"] = preferences["dashboard_chart_type"]
chart_type = st.sidebar.selectbox(
    "Chart type",
    CHART_TYPES,
    key="dashboard_chart_type",
)

choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

st.caption(f"Showing insights for **{dataset_category}** · Filtered by **{category}**")
st.subheader("At a glance")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())
average_by_category = df.groupby(category)[value].mean()
c4.metric("Highest average category", average_by_category.idxmax())

st.divider()
st.subheader("Explore the breakdown")
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"{aggregation} {value} per {category}")
aggregation_functions = {
    "Average": "mean",
    "Sum": "sum",
    "Maximum": "max",
    "Minimum": "min",
}
grouped_values = df.groupby(category)[value].agg(aggregation_functions[aggregation])
chart_renderers = {
    "Bar": st.bar_chart,
    "Line": st.line_chart,
    "Area": st.area_chart,
}
chart_renderers[chart_type](grouped_values.rename(f"{aggregation} {value}"))

st.divider()
st.subheader(f"{chart_type} view of {value} by row")
chart_renderers[chart_type](df[value].reset_index(drop=True))
