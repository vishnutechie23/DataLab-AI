
import streamlit as st


def apply_custom_css():

    st.markdown("""
    <style>

    /* =====================================
       DATALAB AI - GLOBAL DESIGN SYSTEM
    ===================================== */

    :root {
        --background: #101D32;
        --sidebar: #14233A;
        --surface: #192B45;
        --surface-hover: #203550;
        --border: #30445F;
        --gold: #D6A84F;
        --gold-hover: #E5BC68;
        --text: #F4F6FA;
        --muted: #AAB8CA;
    }

    /* Main application */

    .stApp {
        background: var(--background);
        color: var(--text);
    }

    .block-container {
        max-width: 1450px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }

    /* Typography */

    h1, h2, h3, h4 {
        color: var(--text) !important;
        font-weight: 700 !important;
        letter-spacing: -0.4px;
    }

    p, label, .stMarkdown {
        color: #D5DEEA;
    }

    [data-testid="stCaptionContainer"] {
        color: var(--muted);
    }

    /* Sidebar */

    [data-testid="stSidebar"] {
        background: var(--sidebar);
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span {
        color: #DCE5F0;
    }

    [data-testid="stSidebarNav"] {
        padding-top: 1rem;
    }

    [data-testid="stSidebarNav"] a {
        border-radius: 9px;
        margin: 4px 10px;
        padding: 9px 12px;
        transition: all 0.2s ease;
    }

    [data-testid="stSidebarNav"] a[aria-current="page"] {
        background: #30435C !important;
        border-left: 3px solid var(--gold);
        color: var(--gold) !important;
        font-weight: 700;
    }

    [data-testid="stSidebarNav"] a:hover {
        background: var(--surface-hover) !important;
        color: var(--gold-hover) !important;
    }

    /* Header */

    header[data-testid="stHeader"] {
        background: transparent;
    }

    /* Metric Cards */

    [data-testid="stMetric"] {
        background: var(--surface);
        border: 1px solid var(--border);
        padding: 18px 20px;
        border-radius: 12px;
        transition: border-color 0.2s ease;
    }

    [data-testid="stMetric"]:hover {
        border-color: var(--gold);
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted) !important;
    }

    [data-testid="stMetricValue"] {
        color: var(--gold) !important;
        font-weight: 700;
    }

    /* Buttons */

    .stButton > button,
    .stDownloadButton > button {
        background: var(--gold);
        color: #17243A;
        border: 1px solid var(--gold);
        border-radius: 9px;
        padding: 0.55rem 1.1rem;
        font-weight: 700;
        transition: all 0.2s ease;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background: var(--gold-hover);
        color: #101D32;
        border-color: var(--gold-hover);
    }

    .stButton > button:focus,
    .stDownloadButton > button:focus {
        box-shadow: 0 0 0 2px rgba(214, 168, 79, 0.3);
    }

    /* Input fields */

    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea {
        background: var(--surface) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px !important;
    }

    [data-baseweb="select"] > div {
        background: var(--surface);
        border-color: var(--border);
        border-radius: 8px;
    }

    /* File uploader */

    [data-testid="stFileUploader"] {
        background: var(--surface);
        border: 1px dashed #60738D;
        border-radius: 12px;
        padding: 12px;
    }

    /* Dataframes */

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 10px;
        overflow: hidden;
    }

    /* Tabs */

    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        border-bottom: 1px solid var(--border);
    }

    .stTabs [data-baseweb="tab"] {
        color: var(--muted);
    }

    .stTabs [aria-selected="true"] {
        color: var(--gold) !important;
    }

    /* Expanders */

    [data-testid="stExpander"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 10px;
    }

    /* Alerts */

    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    /* Progress */

    [data-testid="stProgressBar"] > div > div {
        background: var(--gold);
    }

    /* Dividers */

    hr {
        border-color: var(--border);
    }

    /* Home page custom components */

    .hero-card {
        background: linear-gradient(
            120deg,
            #1C304C 0%,
            #243B59 100%
        );
        border: 1px solid #405573;
        border-radius: 18px;
        padding: 38px 36px;
        margin-bottom: 25px;
    }

    .hero-label {
        display: inline-block;
        background: rgba(214, 168, 79, 0.13);
        color: var(--gold-hover);
        border: 1px solid rgba(214, 168, 79, 0.35);
        padding: 6px 12px;
        border-radius: 30px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1px;
        margin-bottom: 15px;
    }

    .hero-title {
        color: #FFFFFF;
        font-size: 36px;
        font-weight: 800;
        margin-bottom: 12px;
        letter-spacing: -1px;
    }

    .hero-description {
        color: #C3D0DF;
        font-size: 16px;
        line-height: 1.8;
        max-width: 720px;
    }

    .feature-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 23px 20px;
        min-height: 165px;
        height: 100%;
        transition: all 0.2s ease;
    }

    .feature-card:hover {
        border-color: var(--gold);
        background: var(--surface-hover);
        transform: translateY(-3px);
    }

    .feature-icon {
        font-size: 27px;
        margin-bottom: 13px;
    }

    .feature-title {
        color: #FFFFFF;
        font-size: 18px;
        font-weight: 700;
        margin-bottom: 9px;
    }

    .feature-description {
        color: var(--muted);
        font-size: 14px;
        line-height: 1.6;
    }

    .section-label {
        color: var(--gold);
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        margin-bottom: 8px;
    }

    .workflow-card {
        background: #172941;
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 18px;
        height: 100%;
    }

    .workflow-number {
        color: var(--gold);
        font-size: 13px;
        font-weight: 800;
        margin-bottom: 8px;
    }

    .workflow-title {
        color: #FFFFFF;
        font-size: 16px;
        font-weight: 700;
        margin-bottom: 6px;
    }

    .workflow-description {
        color: var(--muted);
        font-size: 13px;
        line-height: 1.5;
    }

    /* Responsive */

    @media (max-width: 768px) {

        .block-container {
            padding: 1.2rem 1rem 2rem;
        }

        .hero-card {
            padding: 25px 20px;
        }

        .hero-title {
            font-size: 27px;
        }

    }

    </style>
    """, unsafe_allow_html=True)
