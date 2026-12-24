import streamlit as st

from app_model.db import connect_database
from app_model.preferences import (
    CHART_TYPES,
    get_user_preferences,
    save_user_preferences,
)
from app_model.records import CATEGORY_OPTIONS
from app_model.session import require_login
from app_model.ui import apply_theme, page_header

st.set_page_config(page_title="Preferences", layout="wide")
apply_theme()
require_login()

page_header(
    "Your preferences",
    "Choose the defaults used when you return to the app.",
    "PERSONAL SETTINGS",
)

conn = connect_database()
user_id = st.session_state["user_id"]
preferences = get_user_preferences(conn, user_id)

with st.form("preferences_form"):
    preferred_dataset = st.selectbox(
        "Default dataset",
        CATEGORY_OPTIONS,
        index=CATEGORY_OPTIONS.index(preferences["preferred_dataset"]),
    )
    dashboard_chart_type = st.selectbox(
        "Default dashboard chart",
        CHART_TYPES,
        index=CHART_TYPES.index(preferences["dashboard_chart_type"]),
    )
    saved = st.form_submit_button("Save preferences")

if saved:
    save_user_preferences(
        conn,
        user_id,
        preferred_dataset,
        dashboard_chart_type,
    )
    st.session_state["dataset_category"] = preferred_dataset
    st.session_state["dashboard_chart_type"] = dashboard_chart_type
    st.success("Your preferences have been saved.")

conn.close()
