import streamlit as st

def require_login():
    if not st.session_state.get("logged_in", False):
        st.warning("Please log in first: go to the Home page and log in.")
        st.stop()

# at the top of every protected page
