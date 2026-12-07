
import streamlit as st

from modules.data_loader import get_active_dataframe, get_uploaded_filename
from utils.Style import apply_custom_css
from utils.auth import require_auth

# ---------------- AUTHENTICATION ----------------
user = require_auth()

# ---------------- DASHBOARD ----------------
apply_custom_css()

st.title("📊 Dashboard")
st.caption(f"Welcome, {user['full_name']}!")
st.caption("Your data analytics overview at a glance.")

st.divider()

df = get_active_dataframe()
file_name = get_uploaded_filename()

if df is not None:

    # Dataset Information
    st.markdown("### 📁 Current Dataset")
    st.info(f"**File Name:** {file_name}")

    # Dataset Overview
    st.markdown("### 📈 Dataset Overview")

    total_rows = df.shape[0]
    total_columns = df.shape[1]
    missing_values = int(df.isnull().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    total_cells = total_rows * total_columns

    completeness = (
        ((total_cells - missing_values) / total_cells) * 100
        if total_cells else 100
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Records", f"{total_rows:,}")

    with col2:
        st.metric("Total Columns", f"{total_columns:,}")

    with col3:
        st.metric("Missing Values", f"{missing_values:,}")

    with col4:
        st.metric("Duplicate Rows", f"{duplicate_rows:,}")

    st.divider()

    # Data Quality
    st.markdown("### 🎯 Data Quality")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.write("Data Completeness")
        st.progress(completeness / 100)
        st.caption(f"{completeness:.2f}% complete")

    with col2:
        st.metric("Data Quality", f"{completeness:.2f}%")

    st.divider()

    # Dataset Preview
    st.markdown("### 👀 Dataset Preview")

    preview_rows = st.selectbox(
        "Number of rows to display",
        [5, 10, 20, 50],
        index=1
    )

    st.dataframe(
        df.head(preview_rows),
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No dataset loaded yet. Please visit Upload Data "
        "and upload a CSV or Excel file."
    )
