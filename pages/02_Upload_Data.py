
import streamlit as st
import pandas as pd

from utils.Style import apply_custom_css
from utils.auth import require_auth
from utils.api_client import api_request


# ---------------- CONFIGURATION ----------------

MAX_FILE_SIZE = 25 * 1024 * 1024  # 25 MB
ALLOWED_EXTENSIONS = [".csv", ".xlsx", ".xls"]


# ---------------- AUTHENTICATION ----------------

user = require_auth()
apply_custom_css()


# ---------------- PAGE HEADER ----------------

st.title("📂 Upload Dataset")
st.caption(
    "Import, validate and preview your dataset before starting analysis."
)

st.divider()


# ---------------- FILE UPLOAD ----------------

st.markdown("### 📁 Choose Your Dataset")

st.info(
    "Supported formats: CSV, XLSX and XLS | Maximum file size: 25 MB"
)

uploaded_file = st.file_uploader(
    "Drag and drop your file here",
    type=["csv", "xlsx", "xls"],
    max_upload_size=25,
    help="Upload a CSV or Excel dataset up to 25 MB."
)


if uploaded_file is not None:

    file_signature = (
        uploaded_file.name,
        uploaded_file.size
    )

    extension = "." + uploaded_file.name.rsplit(".", 1)[-1].lower()

    # ---------------- FRONTEND VALIDATION ----------------

    if extension not in ALLOWED_EXTENSIONS:
        st.error("Unsupported file format.")
        st.stop()

    if uploaded_file.size == 0:
        st.error("The uploaded file is empty.")
        st.stop()

    if uploaded_file.size > MAX_FILE_SIZE:
        st.error("File size exceeds the 25 MB upload limit.")
        st.stop()

    # ---------------- UPLOAD TO BACKEND ----------------

    if (
        st.session_state.get("upload_signature") != file_signature
        or "df" not in st.session_state
    ):

        progress = st.progress(0)

        try:
            with st.spinner("Uploading and validating your dataset..."):

                token = st.session_state.get("access_token")

                if not token:
                    st.error("Session expired. Please login again.")
                    st.stop()

                uploaded_file.seek(0)
                progress.progress(20)

                response = api_request(
                    "POST",
                    "/uploads/",
                    headers={
                        "Authorization": f"Bearer {token}"
                    },
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file,
                            uploaded_file.type
                        )
                    },
                    timeout=300
                )

                progress.progress(65)

                if response is None:
                    st.error(
                        "Unable to connect to the backend server."
                    )
                    st.stop()

                if response.status_code != 200:

                    try:
                        error_message = response.json().get(
                            "detail",
                            "Dataset upload failed."
                        )
                    except (ValueError, AttributeError):
                        error_message = (
                            f"Upload failed (HTTP {response.status_code})."
                        )

                    st.error(error_message)
                    st.stop()

                upload_result = response.json()

                # ---------------- READ DATASET ----------------

                uploaded_file.seek(0)

                try:
                    if extension == ".csv":
                        df = pd.read_csv(uploaded_file)
                    else:
                        df = pd.read_excel(uploaded_file)

                except Exception:
                    st.error(
                        "Unable to read the dataset. "
                        "Please check the file structure and format."
                    )
                    st.stop()

                if df.empty or len(df.columns) == 0:
                    st.error("The uploaded dataset contains no data.")
                    st.stop()

                progress.progress(90)

                # ---------------- SESSION STORAGE ----------------

                st.session_state["df"] = df
                st.session_state["file_name"] = uploaded_file.name
                st.session_state["upload_signature"] = file_signature
                st.session_state["upload_id"] = upload_result["upload_id"]

                # Reset previous analysis results
                reset_keys = [
                    "cleaned_df",
                    "pdf_report",
                    "cleaning_history",
                    "eda_results",
                    "insights",
                    "visualization_results",
                    "last_question",
                    "last_answer"
                ]

                for key in reset_keys:
                    st.session_state.pop(key, None)

                progress.progress(100)
                st.success("Dataset uploaded successfully!")

        except Exception as e:
            st.error(
                "An unexpected error occurred while uploading the dataset."
            )
            st.caption(str(e))
            st.stop()

    else:
        st.success("Previously uploaded dataset is active.")

    # ---------------- DATASET OVERVIEW ----------------

    df = st.session_state["df"]

    st.divider()
    st.markdown("### 📊 Dataset Overview")

    total_rows = df.shape[0]
    total_columns = df.shape[1]
    missing_values = int(df.isnull().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    total_cells = total_rows * total_columns

    completeness = (
        ((total_cells - missing_values) / total_cells) * 100
        if total_cells > 0 else 0
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Rows", f"{total_rows:,}")

    with col2:
        st.metric("Total Columns", f"{total_columns:,}")

    with col3:
        st.metric("Missing Values", f"{missing_values:,}")

    col4, col5, col6 = st.columns(3)

    with col4:
        st.metric("Duplicate Rows", f"{duplicate_rows:,}")

    with col5:
        st.metric("Data Completeness", f"{completeness:.2f}%")

    with col6:
        st.metric(
            "File Size",
            f"{uploaded_file.size / (1024 * 1024):.2f} MB"
        )

    st.progress(completeness / 100)

    # ---------------- FILE DETAILS ----------------

    st.divider()
    st.markdown("### 📄 File Information")

    st.write(f"**Filename:** {st.session_state['file_name']}")
    st.write(f"**File Format:** {extension.upper()}")
    st.write(f"**Upload ID:** {st.session_state.get('upload_id', 'N/A')}")

    # ---------------- DATASET PREVIEW ----------------

    st.divider()
    st.markdown("### 👀 Dataset Preview")

    preview_rows = st.selectbox(
        "Select preview rows",
        [5, 10, 20, 50],
        index=1
    )

    st.dataframe(
        df.head(preview_rows),
        use_container_width=True,
        hide_index=True
    )

    # ---------------- COLUMN INFORMATION ----------------

    with st.expander("View Column Information"):

        column_info = pd.DataFrame({
            "Column Name": df.columns.astype(str),
            "Data Type": df.dtypes.astype(str).values,
            "Missing Values": df.isnull().sum().values,
            "Unique Values": df.nunique().values
        })

        st.dataframe(
            column_info,
            use_container_width=True,
            hide_index=True
        )

else:

    st.info(
        "Please upload a CSV or Excel dataset to get started."
    )

    st.markdown(
        """
        **What happens after uploading?**

        1. Dataset validation
        2. Data overview
        3. Missing value detection
        4. Duplicate row detection
        5. Dataset preview
        """
    )
