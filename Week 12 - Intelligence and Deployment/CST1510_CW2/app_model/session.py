"""
session.py - remember who is logged in.
"""

import streamlit as st


def init_session():
    """Make sure the login values exist."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""
    if "user_id" not in st.session_state:
        st.session_state["user_id"] = None


def log_in(username, role, user_id):
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role
    st.session_state["user_id"] = user_id


def log_out():
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""
    st.session_state["user_id"] = None
    st.session_state.pop("dataset_category", None)
    st.session_state.pop("dashboard_chart_type", None)


def require_login():
    """Stop a page if the user is not logged in."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()
    if st.session_state["user_id"] is None:
        st.session_state["logged_in"] = False
        st.warning("Please log in again to continue.")
        st.stop()
    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")
