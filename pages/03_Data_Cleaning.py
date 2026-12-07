
import streamlit as st
import pandas as pd

from utils.Style import apply_custom_css
from utils.auth import require_auth
from utils.api_client import log_activity

from modules.data_loader import get_original_dataframe
from modules.data_cleaning import (
    remove_missing_values,
    fill_missing_values,
    remove_duplicates,
    get_cleaning_summary
)

require_auth()
apply_custom_css()

st.title("🧹 Data Cleaning")
st.caption("Clean, transform and improve your dataset quality.")

st.divider()

original_df = get_original_dataframe()

if original_df is None:
    st.warning("Please upload a dataset first.")
    st.stop()

if "cleaned_df" not in st.session_state:
    st.session_state["cleaned_df"] = original_df.copy()

df = st.session_state["cleaned_df"].copy()

# Current Dataset Status
st.subheader("📊 Current Dataset Status")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Records", f"{len(df):,}")

with col2:
    st.metric("Total Columns", f"{df.shape[1]:,}")

with col3:
    st.metric("Missing Values", f"{df.isnull().sum().sum():,}")

with col4:
    st.metric("Duplicate Rows", f"{df.duplicated().sum():,}")

st.divider()

# Cleaning Options
st.subheader("⚙️ Cleaning Options")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Missing Values")

    missing_option = st.selectbox(
        "Choose handling method",
        [
            "Keep Missing Values",
            "Remove Rows with Missing Values",
            "Fill with Median / Mode"
        ]
    )

with col2:
    st.markdown("#### Duplicate Records")

    remove_duplicate_option = st.checkbox(
        "Remove duplicate rows"
    )

st.divider()

# Apply Cleaning
if st.button("🧹 Apply Cleaning", type="primary"):

    cleaned = df.copy()

    rows_before = len(cleaned)
    missing_before = int(cleaned.isnull().sum().sum())
    duplicates_before = int(cleaned.duplicated().sum())

    try:
        if missing_option == "Remove Rows with Missing Values":
            cleaned = remove_missing_values(cleaned)

        elif missing_option == "Fill with Median / Mode":
            cleaned = fill_missing_values(cleaned)

        if remove_duplicate_option:
            cleaned = remove_duplicates(cleaned)

        # Save cleaned dataset
        st.session_state["cleaned_df"] = cleaned

        # Record activity in PostgreSQL
        activity_saved = log_activity(
            "data_cleaning",
            {
                "missing_values_method": missing_option,
                "duplicate_removal": remove_duplicate_option,
                "rows_before": rows_before,
                "rows_after": len(cleaned),
                "rows_removed": rows_before - len(cleaned),
                "missing_values_before": missing_before,
                "missing_values_after": int(
                    cleaned.isnull().sum().sum()
                ),
                "duplicates_before": duplicates_before,
                "duplicates_after": int(
                    cleaned.duplicated().sum()
                )
            }
        )

        if activity_saved:
            st.success("Data cleaning completed and activity recorded!")
        else:
            st.warning(
                "Data cleaning completed, but activity logging failed."
            )

        st.rerun()

    except Exception as e:
        st.error(f"Data cleaning failed: {e}")

st.divider()

# Before vs After
st.subheader("📈 Before vs After Cleaning")

summary = get_cleaning_summary(
    original_df,
    st.session_state["cleaned_df"]
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Original Records",
        f"{summary['Original Rows']:,}"
    )

with col2:
    st.metric(
        "Current Records",
        f"{summary['Cleaned Rows']:,}",
        delta=summary["Cleaned Rows"] - summary["Original Rows"]
    )

with col3:
    st.metric(
        "Remaining Missing Values",
        f"{summary['Remaining Missing Values']:,}"
    )

st.divider()

# Cleaning Summary
st.subheader("📋 Cleaning Summary")

summary_df = pd.DataFrame(
    list(summary.items()),
    columns=["Metric", "Value"]
)

st.dataframe(
    summary_df,
    use_container_width=True,
    hide_index=True
)

st.divider()

# Preview
st.subheader("👀 Cleaned Dataset Preview")

st.dataframe(
    st.session_state["cleaned_df"].head(10),
    use_container_width=True,
    hide_index=True
)

# Download
st.download_button(
    "⬇️ Download Cleaned Dataset",
    data=st.session_state["cleaned_df"].to_csv(
        index=False
    ).encode("utf-8"),
    file_name="cleaned_dataset.csv",
    mime="text/csv"
)
