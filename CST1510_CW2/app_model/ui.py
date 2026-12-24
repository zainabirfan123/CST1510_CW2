from html import escape

import streamlit as st

from app_model.preferences import get_user_preferences
from app_model.records import CATEGORY_OPTIONS


_STYLE = """
<style>
    :root {
        --ink: #172b4d;
        --muted: #64748b;
        --teal: #0f8b8d;
        --navy: #14243a;
    }

    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(ellipse at 92% 0%, rgba(15, 139, 141, 0.08), transparent 34rem),
            #f4f7fb;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stMain"] > div {
        padding-top: 1.5rem;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #14243a 0%, #1c3852 100%);
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"],
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p {
        color: #edf5f7;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] * {
        color: #172b4d;
    }

    .page-hero {
        position: relative;
        overflow: hidden;
        margin: 0 0 1.5rem;
        padding: 1.8rem 2rem;
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 20px;
        color: #fff;
        background: linear-gradient(120deg, #14243a 0%, #1d5262 66%, #0f8b8d 100%);
        box-shadow: 0 14px 34px rgba(20, 36, 58, 0.16);
    }

    .page-hero::after {
        position: absolute;
        top: -5.5rem;
        right: -2rem;
        width: 17rem;
        height: 17rem;
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.045);
        content: "";
    }

    .page-hero .eyebrow {
        margin: 0 0 0.45rem;
        color: #a7e6dc;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
    }

    .page-hero h1 {
        position: relative;
        z-index: 1;
        margin: 0;
        color: #fff;
        font-size: clamp(2rem, 4vw, 2.8rem);
        font-weight: 750;
        letter-spacing: -0.035em;
        line-height: 1.12;
    }

    .page-hero .subtitle {
        position: relative;
        z-index: 1;
        max-width: 48rem;
        margin: 0.65rem 0 0;
        color: #d7e8ee;
        font-size: 1rem;
    }

    [data-testid="stMetric"] {
        min-height: 7rem;
        padding: 1rem 1.1rem;
        border: 1px solid #e4ebf2;
        border-radius: 16px;
        background: #fff;
        box-shadow: 0 5px 16px rgba(20, 36, 58, 0.055);
    }

    [data-testid="stMetricLabel"] {
        color: #64748b;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #14243a;
        font-weight: 750;
    }

    [data-testid="stTabs"] [role="tablist"] {
        gap: 0.4rem;
        border-bottom: 1px solid #dce5ed;
    }

    [data-testid="stTabs"] button[role="tab"] {
        border-radius: 10px 10px 0 0;
        color: #52657a;
        font-weight: 650;
    }

    [data-testid="stTabs"] button[aria-selected="true"] {
        color: #087c7e;
    }

    [data-testid="stForm"] {
        padding: 1.25rem;
        border: 1px solid #e4ebf2;
        border-radius: 16px;
        background: #fff;
        box-shadow: 0 5px 16px rgba(20, 36, 58, 0.045);
    }

    [data-testid="stDataFrame"] {
        overflow: hidden;
        border: 1px solid #e1e9f0;
        border-radius: 14px;
        background: #fff;
    }

    .stButton > button,
    [data-testid="stFormSubmitButton"] > button {
        border: 0;
        border-radius: 10px;
        color: #fff;
        background: linear-gradient(120deg, #0f8b8d, #087c7e);
        font-weight: 650;
        box-shadow: 0 4px 10px rgba(15, 139, 141, 0.18);
        transition: transform 120ms ease, box-shadow 120ms ease;
    }

    .stButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        border: 0;
        color: #fff;
        background: #087c7e;
        box-shadow: 0 7px 15px rgba(15, 139, 141, 0.25);
        transform: translateY(-1px);
    }

    [data-testid="stAlert"] {
        border-radius: 12px;
    }

    @media (max-width: 700px) {
        .page-hero {
            padding: 1.4rem;
            border-radius: 16px;
        }
    }
</style>
"""


def apply_theme():
    st.markdown(_STYLE, unsafe_allow_html=True)


def page_header(title, subtitle, eyebrow="CST1510 DATA STUDIO"):
    st.markdown(
        (
            '<section class="page-hero">'
            f'<p class="eyebrow">{escape(eyebrow)}</p>'
            f"<h1>{escape(title)}</h1>"
            f'<p class="subtitle">{escape(subtitle)}</p>'
            "</section>"
        ),
        unsafe_allow_html=True,
    )


def dataset_category_selector(conn, user_id):
    preferences = get_user_preferences(conn, user_id)
    if "dataset_category" not in st.session_state:
        st.session_state["dataset_category"] = preferences["preferred_dataset"]
    return st.sidebar.radio(
        "Dataset category",
        CATEGORY_OPTIONS,
        key="dataset_category",
    )
