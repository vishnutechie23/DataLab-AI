
import streamlit as st

from utils.config import APP_NAME, APP_TAGLINE, APP_ICON

st.set_page_config(
    page_title=APP_NAME,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Global CSS
st.markdown("""
<style>

/* Main Background */
.stApp {
    background-color: #101D32;
    color: #FFFFFF;
}

/* Main Content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Headings */
h1, h2, h3 {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

/* Paragraphs */
p, label, .stMarkdown {
    color: #D5DEEA;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #16243B;
    border-right: 1px solid #293B59;
}

/* Sidebar Text */
[data-testid="stSidebar"] * {
    color: #E5ECF5;
}

/* Metric Cards */
[data-testid="stMetric"] {
    background-color: #1A2B45;
    border: 1px solid #304766;
    padding: 18px;
    border-radius: 12px;
}

/* Metric Values */
[data-testid="stMetricValue"] {
    color: #00C9DB;
}

/* Buttons */
.stButton > button {
    background-color: #6C63FF;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0.5rem 1rem;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #554CE6;
    color: white;
    border: none;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #304766;
    border-radius: 10px;
}

/* Dividers */
hr {
    border-color: #304766;
}


/* Streamlit Header */
header[data-testid="stHeader"] {
    background: transparent;
}

/* Sidebar Navigation */
[data-testid="stSidebarNav"] a[aria-current="page"] {
    background-color: #6C63FF !important;
    color: #FFFFFF !important;
    border-radius: 8px;
}

/* Sidebar Hover */
[data-testid="stSidebarNav"] a:hover {
    background-color: #243957 !important;
    color: #00C9DB !important;
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)


# Home Page
st.title("📊 DataLab AI")

st.subheader(APP_TAGLINE)

st.markdown(
    "An intelligent workspace to upload, clean, analyze, "
    "and visualize your datasets."
)

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 📂 Upload")
    st.write("Import your CSV and Excel datasets.")

with col2:
    st.markdown("### 🔍 Analyze")
    st.write("Explore data quality, statistics and insights.")

with col3:
    st.markdown("### 📈 Visualize")
    st.write("Create interactive charts and reports.")

st.divider()

st.info(
    "Get started by selecting Upload Data from the sidebar."
)

# Samjho hum kya kar rahe hain:
# - import streamlit as st – Streamlit library import kar rahe hain.
# - st.set_page_config() – Browser tab aur page layout configure karta hai.
# - st.title() – Main heading display karta hai.
# - st.subheader() – Secondary heading display karta hai.
# - st.write() – Text display karta hai.