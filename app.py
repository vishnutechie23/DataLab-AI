
import streamlit as st

from utils.config import APP_NAME, APP_TAGLINE, APP_ICON
from utils.Style import apply_custom_css


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title=APP_NAME,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------- GLOBAL STYLING ----------------

apply_custom_css()


# ---------------- HERO SECTION ----------------

st.markdown(
    """
<div class="hero-card">
<div class="hero-label">AI-POWERED ANALYTICS PLATFORM</div>
<div class="hero-title">Welcome to DataLab AI</div>
<div class="hero-description">
Your intelligent workspace for transforming raw data
into meaningful insights. Upload datasets, improve data
quality, explore patterns and create powerful visualizations
in one place.
</div>
</div>
""",
    unsafe_allow_html=True
)


# ---------------- PLATFORM FEATURES ----------------

st.markdown(
    """
<div class="section-label">PLATFORM CAPABILITIES</div>
<h2 style="margin-top:0;">Everything you need to analyze data</h2>
""",
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)

features = [
    (
        "📂",
        "Upload Data",
        "Import CSV and Excel datasets with validation and detailed dataset information."
    ),
    (
        "🧹",
        "Data Cleaning",
        "Handle missing values, duplicates, outliers and improve overall data quality."
    ),
    (
        "🔍",
        "Explore & Analyze",
        "Discover patterns, statistical summaries and meaningful insights from your data."
    )
]

for column, feature in zip(
    [col1, col2, col3],
    features
):
    icon, title, description = feature

    with column:
        st.markdown(
            f"""
<div class="feature-card">
<div class="feature-icon">{icon}</div>
<div class="feature-title">{title}</div>
<div class="feature-description">{description}</div>
</div>
""",
            unsafe_allow_html=True
        )


st.write("")


# ---------------- WORKFLOW ----------------

st.markdown(
    """
<div class="section-label">YOUR WORKFLOW</div>
<h2 style="margin-top:0;">From raw data to insights</h2>
""",
    unsafe_allow_html=True
)

workflow = [
    ("01", "Upload", "Import your dataset."),
    ("02", "Clean", "Improve data quality."),
    ("03", "Analyze", "Explore patterns and insights."),
    ("04", "Visualize", "Create charts and reports.")
]

columns = st.columns(4)

for column, item in zip(columns, workflow):

    number, title, description = item

    with column:
        st.markdown(
            f"""
<div class="workflow-card">
<div class="workflow-number">STEP {number}</div>
<div class="workflow-title">{title}</div>
<div class="workflow-description">{description}</div>
</div>
""",
            unsafe_allow_html=True
        )


# ---------------- FOOTER ----------------

st.write("")
st.divider()

st.markdown(
    f"""
<div style="text-align:center;padding:12px 0;">
<span style="color:#D6A84F;font-weight:700;">{APP_NAME}</span>
<span style="color:#8293A9;">
| Intelligent Data Analytics
</span>
</div>
""",
    unsafe_allow_html=True
)
