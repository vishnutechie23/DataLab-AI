
import streamlit as st
import pandas as pd

from modules.data_loader import get_active_dataframe, get_uploaded_filename
from utils.Style import apply_custom_css
from utils.auth import require_auth
from utils.api_client import api_request


# ---------------- AUTHENTICATION ----------------
user = require_auth()

# ---------------- DASHBOARD ----------------
apply_custom_css()

st.title("📊 Dashboard")
st.caption(f"Welcome, {user['full_name']}!")
st.caption("Your personal data analytics overview.")

st.divider()


# ---------------- API DATA ----------------
token = st.session_state.get("access_token")

headers = {
    "Authorization": f"Bearer {token}"
} if token else {}


def fetch_api_data(endpoint):
    try:
        response = api_request(
            "GET",
            endpoint,
            headers=headers
        )

        if response is not None and response.status_code == 200:
            return response.json()

    except (ValueError, TypeError):
        pass

    return None


upload_data = fetch_api_data("/uploads/history")
activity_data = fetch_api_data("/activity/history")

uploads = upload_data.get("uploads", []) if upload_data else []
activities = activity_data.get("activities", []) if activity_data else []


# ---------------- DASHBOARD OVERVIEW ----------------
st.markdown("### 📈 Dashboard Overview")

total_datasets = len(uploads)

total_uploaded_rows = sum(
    int(item.get("row_count") or 0)
    for item in uploads
)

recent_activity_count = len(activities)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Datasets", f"{total_datasets:,}")

with col2:
    st.metric("Total Uploaded Rows", f"{total_uploaded_rows:,}")

with col3:
    st.metric("Recent Activities", f"{recent_activity_count:,}")

st.divider()


# ---------------- CURRENT DATASET ----------------
df = get_active_dataframe()
file_name = get_uploaded_filename()

st.markdown("### 📁 Current Dataset")

if df is not None:

    st.info(f"**File Name:** {file_name}")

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

    st.markdown("#### 🎯 Data Quality")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.write("Data Completeness")
        st.progress(completeness / 100)
        st.caption(f"{completeness:.2f}% complete")

    with col2:
        st.metric("Completeness", f"{completeness:.2f}%")

    st.markdown("#### 👀 Dataset Preview")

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
        "No active dataset loaded. Visit Upload Data "
        "to upload a CSV or Excel file."
    )

st.divider()


# ---------------- DATASET LIBRARY ----------------
st.markdown("### 🗂️ Dataset Library")

if uploads:

    library_df = pd.DataFrame(uploads)

    display_columns = [
        "filename",
        "file_extension",
        "file_size_bytes",
        "row_count",
        "column_count",
        "uploaded_at",
        "status"
    ]

    available_columns = [
        col for col in display_columns
        if col in library_df.columns
    ]

    st.dataframe(
        library_df[available_columns],
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No previous dataset uploads found.")

st.divider()


# ---------------- RECENT ACTIVITY ----------------
st.markdown("### 🕒 Recent Activity")

if activities:

    activity_df = pd.DataFrame(activities)

    display_columns = [
        "action",
        "status",
        "created_at"
    ]

    available_columns = [
        col for col in display_columns
        if col in activity_df.columns
    ]

    st.dataframe(
        activity_df[available_columns],
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No recent activities found.")
