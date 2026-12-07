
import streamlit as st

from utils.Style import apply_custom_css
from utils.auth import require_auth
from utils.api_client import log_activity

from modules.data_loader import get_active_dataframe
from modules.report_generator import generate_pdf_report

require_auth()
apply_custom_css()

st.title("📄 Reports & Downloads")
st.caption("Generate and download professional reports for your dataset.")

st.divider()

df = get_active_dataframe()

if df is None:
    st.warning("Please upload a dataset first.")
    st.stop()

# Report Overview
st.subheader("📊 Report Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Rows", f"{len(df):,}")

with col2:
    st.metric("Total Columns", f"{df.shape[1]:,}")

with col3:
    st.metric("Missing Values", f"{df.isnull().sum().sum():,}")

with col4:
    st.metric("Duplicate Rows", f"{df.duplicated().sum():,}")

st.divider()

# CSV Download
st.subheader("📥 Download Dataset")

st.write("Download your active dataset, including any applied cleaning.")

st.download_button(
    label="⬇️ Download Dataset as CSV",
    data=df.to_csv(index=False).encode("utf-8"),
    file_name="datalab_dataset.csv",
    mime="text/csv",
    use_container_width=True
)

st.divider()

# PDF Report
st.subheader("📑 Generate PDF Report")

st.write(
    "Generate a PDF report containing dataset summary "
    "and column-level information."
)

if st.button("📄 Generate PDF Report", type="primary"):

    try:
        pdf_data = generate_pdf_report(df)

        st.session_state["pdf_report"] = pdf_data

        activity_saved = log_activity(
            "report_generation",
            {
                "filename": st.session_state.get("file_name"),
                "total_rows": int(df.shape[0]),
                "total_columns": int(df.shape[1]),
                "report_format": "PDF"
            }
        )

        st.success("PDF report generated successfully!")

        if not activity_saved:
            st.warning("Report generated, but activity logging failed.")

    except Exception as e:
        st.error(f"Report generation failed: {e}")

if st.session_state.get("pdf_report"):

    st.download_button(
        label="⬇️ Download PDF Report",
        data=st.session_state["pdf_report"],
        file_name="DataLab_AI_Report.pdf",
        mime="application/pdf",
        use_container_width=True
    )
