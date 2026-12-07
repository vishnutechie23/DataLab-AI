
import streamlit as st


def apply_custom_css():

    st.markdown("""
    <style>

    .stApp {
        background-color: #101D32;
        color: #FFFFFF;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    h1, h2, h3 {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }

    p, label, .stMarkdown {
        color: #D5DEEA;
    }

    [data-testid="stSidebar"] {
        background-color: #16243B;
        border-right: 1px solid #293B59;
    }

    [data-testid="stMetric"] {
        background-color: #1A2B45;
        border: 1px solid #304766;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stMetricValue"] {
        color: #00C9DB;
    }

    .stButton > button {
        background-color: #6C63FF;
        color: white;
        border-radius: 8px;
        border: none;
    }

    .stButton > button:hover {
        background-color: #554CE6;
        color: white;
    }

    [data-testid="stSidebarNav"] a[aria-current="page"] {
        background-color: #6C63FF !important;
        color: white !important;
        border-radius: 8px;
    }

    [data-testid="stSidebarNav"] a:hover {
        background-color: #243957 !important;
        color: #00C9DB !important;
    }

    hr {
        border-color: #304766;
    }

    </style>
    """, unsafe_allow_html=True)
