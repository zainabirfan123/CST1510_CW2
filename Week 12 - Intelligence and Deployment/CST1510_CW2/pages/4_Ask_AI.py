"""
pages/4_Ask_AI.py - Week 12: chat with an AI about your data.
"""

import os

import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.ui import apply_theme, dataset_category_selector, page_header


st.set_page_config(page_title="Ask AI", layout="wide")
apply_theme()
require_login()


def find_api_key():
    """Look in an environment variable first, then in .streamlit/secrets.toml."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:
        return None


page_header(
    "Ask AI about your data",
    "Ask questions in plain language and explore insights from the selected dataset.",
    f"AI ASSISTANT · {AI_PROVIDER}",
)

api_key = find_api_key()
if not api_key:
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

conn = connect_database()
category = dataset_category_selector(conn, st.session_state["user_id"])
df = get_all_records(conn, category)
conn.close()
if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()

if "chat" not in st.session_state:
    st.session_state["chat"] = []

for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Ask a question about the data")
if question:
    with st.chat_message("user"):
        st.write(question)
    with st.spinner("Thinking..."):
        answer = ask_ai(question, df, api_key, st.session_state["chat"])
    with st.chat_message("assistant"):
        st.write(answer)
    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]

if st.session_state["chat"] and st.button("Clear chat"):
    st.session_state["chat"] = []
    st.rerun()
