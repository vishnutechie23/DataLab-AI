
import streamlit as st
import pandas as pd

from utils.Style import apply_custom_css
from utils.auth import require_auth
from utils.api_client import api_request

# Authentication
user = require_auth()

apply_custom_css()

st.title("📂 Upload Dataset")
st.caption("Import your CSV or Excel dataset to begin your analysis.")

st.divider()

st.markdown("### 📁 Choose Your Dataset")
st.write("Supported formats: CSV, XLSX and XLS")

uploaded_file = st.file_uploader(
    "Drag and drop your file here",
    type=["csv", "xlsx", "xls"],
    help="Upload a CSV or Excel file."
)

if uploaded_file is not None:

    file_signature = (uploaded_file.name, uploaded_file.size)

    if (
        st.session_state.get("upload_signature") != file_signature
        or "df" not in st.session_state
    ):

        with st.spinner("Uploading dataset to server..."):

            token = st.session_state.get("access_token")

            uploaded_file.seek(0)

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

        if response is None:
            st.error("Unable to connect to the backend server.")
            st.stop()

        if response.status_code != 200:
            try:
                error_message = response.json().get(
                    "detail",
                    "Dataset upload failed."
                )
            except ValueError:
                error_message = "Dataset upload failed."

            st.error(error_message)
            st.stop()

        upload_result = response.json()

        try:
            uploaded_file.seek(0)

            if uploaded_file.name.lower().endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            # Store dataset in Streamlit session
            st.session_state["df"] = df
            st.session_state["file_name"] = uploaded_file.name
            st.session_state["upload_signature"] = file_signature
            st.session_state["upload_id"] = upload_result["upload_id"]

            # Reset previous cleaning and report data
            st.session_state.pop("cleaned_df", None)
            st.session_state.pop("pdf_report", None)

        except Exception as e:
            st.error(f"Unable to read the file: {e}")
            st.stop()

    df = st.session_state["df"]

    st.success("Dataset uploaded successfully!")

    st.divider()

    # Dataset Overview
    st.markdown("### 📊 Dataset Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Rows", f"{df.shape[0]:,}")

    with col2:
        st.metric("Total Columns", f"{df.shape[1]:,}")

    with col3:
        st.metric(
            "Missing Values",
            f"{df.isnull().sum().sum():,}"
        )

    st.divider()

    # Dataset Preview
    st.markdown("### 👀 Dataset Preview")

    st.caption(f"File: {st.session_state['file_name']}")

    preview_rows = st.selectbox(
        "Preview Rows",
        [5, 10, 20, 50],
        index=1
    )

    st.dataframe(
        df.head(preview_rows),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("Please upload a CSV or Excel dataset to get started.")
