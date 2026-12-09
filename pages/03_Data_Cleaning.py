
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
    detect_outliers,
    handle_outliers,
    convert_column_type,
    auto_clean,
    get_cleaning_summary
)


# ---------------- CONFIGURATION ----------------

MAX_HISTORY = 3


# ---------------- AUTHENTICATION ----------------

user = require_auth()
apply_custom_css()


# ---------------- PAGE HEADER ----------------

st.title("🧹 Advanced Data Cleaning")
st.caption(
    "Detect, clean and improve your dataset quality."
)

st.divider()


# ---------------- LOAD DATASET ----------------

original_df = get_original_dataframe()

if original_df is None:
    st.warning("Please upload a dataset first.")
    st.stop()

if "cleaned_df" not in st.session_state:
    st.session_state["cleaned_df"] = original_df.copy()

if "cleaning_history" not in st.session_state:
    st.session_state["cleaning_history"] = []

df = st.session_state["cleaned_df"].copy()


# ---------------- HISTORY HELPER ----------------

def save_cleaning_change(new_df, action):
    history = st.session_state["cleaning_history"]

    history.append({
        "label": action,
        "data": st.session_state["cleaned_df"].copy()
    })

    st.session_state["cleaning_history"] = history[-MAX_HISTORY:]

    st.session_state["cleaned_df"] = new_df.copy()
    st.session_state.pop("auto_clean_preview", None)


def record_activity(action, before_df, after_df):
    log_activity(
        "data_cleaning",
        {
            "operation": action,
            "rows_before": len(before_df),
            "rows_after": len(after_df),
            "rows_removed": len(before_df) - len(after_df),
            "missing_before": int(
                before_df.isnull().sum().sum()
            ),
            "missing_after": int(
                after_df.isnull().sum().sum()
            ),
            "duplicates_before": int(
                before_df.duplicated().sum()
            ),
            "duplicates_after": int(
                after_df.duplicated().sum()
            )
        }
    )


# ---------------- CURRENT STATUS ----------------

st.subheader("📊 Current Dataset Status")

df = st.session_state["cleaned_df"]

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Records", f"{len(df):,}")

with col2:
    st.metric("Total Columns", f"{df.shape[1]:,}")

with col3:
    st.metric(
        "Missing Values",
        f"{df.isnull().sum().sum():,}"
    )

with col4:
    st.metric(
        "Duplicate Rows",
        f"{df.duplicated().sum():,}"
    )

st.divider()


# ---------------- MISSING VALUE ANALYSIS ----------------

st.subheader("🔍 Missing Values Analysis")

missing_data = df.isnull().sum()

missing_data = missing_data[missing_data > 0]

if missing_data.empty:
    st.success("No missing values found!")

else:
    missing_df = pd.DataFrame({
        "Column": missing_data.index.astype(str),
        "Missing Values": missing_data.values,
        "Missing Percentage": (
            missing_data.values / len(df) * 100
        ).round(2)
    })

    st.dataframe(
        missing_df,
        use_container_width=True,
        hide_index=True
    )


# ---------------- DUPLICATE ANALYSIS ----------------

st.divider()

st.subheader("🔁 Duplicate Records")

duplicate_count = int(df.duplicated().sum())

if duplicate_count == 0:
    st.success("No duplicate records found.")

else:
    st.warning(
        f"{duplicate_count:,} duplicate rows detected."
    )

    with st.expander("Preview Duplicate Records"):
        st.dataframe(
            df[df.duplicated(keep=False)].head(20),
            use_container_width=True,
            hide_index=True
        )


# ---------------- OUTLIER ANALYSIS ----------------

st.divider()

st.subheader("📈 Outlier Detection")

outlier_results = detect_outliers(df)

if not outlier_results:
    st.info("No suitable numeric columns for outlier detection.")

else:
    outlier_df = pd.DataFrame([
        {
            "Column": column,
            "Outliers": details["outliers"],
            "Lower Bound": round(details["lower_bound"], 2),
            "Upper Bound": round(details["upper_bound"], 2)
        }
        for column, details in outlier_results.items()
    ])

    st.dataframe(
        outlier_df,
        use_container_width=True,
        hide_index=True
    )


# ---------------- CLEANING OPTIONS ----------------

st.divider()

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


st.markdown("#### Outlier Handling")

numeric_columns = df.select_dtypes(
    include="number"
).columns.tolist()

selected_outlier_columns = st.multiselect(
    "Select numeric columns",
    numeric_columns
)

outlier_method = st.selectbox(
    "Outlier treatment",
    ["Cap", "Remove Rows"],
    help="Cap replaces extreme values with IQR boundaries. Remove Rows deletes rows outside those boundaries."
)


st.markdown("#### Data Type Correction")

type_column = st.selectbox(
    "Select column",
    ["No change"] + df.columns.astype(str).tolist()
)

target_type = st.selectbox(
    "Convert column to",
    ["Numeric", "Datetime", "Text"]
)


# ---------------- APPLY SELECTED CLEANING ----------------

if st.button(
    "🧹 Apply Selected Cleaning",
    type="primary",
    use_container_width=True
):

    cleaned = df.copy()

    try:
        if missing_option == "Remove Rows with Missing Values":
            cleaned = remove_missing_values(cleaned)

        elif missing_option == "Fill with Median / Mode":
            cleaned = fill_missing_values(cleaned)

        if remove_duplicate_option:
            cleaned = remove_duplicates(cleaned)

        if selected_outlier_columns:
            cleaned = handle_outliers(
                cleaned,
                selected_outlier_columns,
                outlier_method
            )

        if type_column != "No change":
            cleaned = convert_column_type(
                cleaned,
                type_column,
                target_type
            )

        if cleaned.equals(df):
            st.info("No changes were required.")
        else:
            save_cleaning_change(
                cleaned,
                "Manual Cleaning"
            )

            record_activity(
                "Manual Cleaning",
                df,
                cleaned
            )

            st.success("Cleaning completed successfully!")
            st.rerun()

    except Exception as e:
        st.error(f"Cleaning failed: {e}")


# ---------------- AUTO CLEAN ----------------

st.divider()

st.subheader("✨ Auto Clean")

st.write(
    "Automatically fill missing values, remove duplicate rows "
    "and cap numeric outliers using the IQR method."
)

st.warning(
    "Auto Clean will modify your current dataset. "
    "Review the preview before approving the changes."
)

if st.button(
    "🔍 Generate Auto Clean Preview",
    use_container_width=True
):

    try:
        st.session_state["auto_clean_preview"] = auto_clean(df)

    except Exception as e:
        st.error(f"Unable to generate preview: {e}")


if "auto_clean_preview" in st.session_state:

    preview_df = st.session_state["auto_clean_preview"]

    st.markdown("#### Auto Clean Preview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Current Rows", f"{len(df):,}")

    with col2:
        st.metric("Preview Rows", f"{len(preview_df):,}")

    with col3:
        st.metric(
            "Remaining Missing Values",
            f"{preview_df.isnull().sum().sum():,}"
        )

    st.dataframe(
        preview_df.head(10),
        use_container_width=True,
        hide_index=True
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "✅ Approve and Apply Auto Clean",
            type="primary",
            use_container_width=True
        ):

            save_cleaning_change(
                preview_df,
                "Auto Clean"
            )

            record_activity(
                "Auto Clean",
                df,
                preview_df
            )

            st.success("Auto Clean applied successfully!")
            st.rerun()

    with col2:
        if st.button(
            "Cancel Preview",
            use_container_width=True
        ):
            st.session_state.pop("auto_clean_preview", None)
            st.rerun()


# ---------------- BEFORE VS AFTER ----------------

st.divider()

st.subheader("📊 Before vs After Cleaning")

current_df = st.session_state["cleaned_df"]

summary = get_cleaning_summary(
    original_df,
    current_df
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
        delta=(
            summary["Cleaned Rows"] -
            summary["Original Rows"]
        )
    )

with col3:
    st.metric(
        "Remaining Missing Values",
        f"{summary['Remaining Missing Values']:,}"
    )

summary_df = pd.DataFrame(
    list(summary.items()),
    columns=["Metric", "Value"]
)

st.dataframe(
    summary_df,
    use_container_width=True,
    hide_index=True
)


# ---------------- CLEANING HISTORY ----------------

st.divider()

st.subheader("🕘 Cleaning History")

history = st.session_state["cleaning_history"]

if not history:
    st.info("No cleaning operations performed yet.")

else:
    for index, item in enumerate(reversed(history), start=1):
        st.write(f"{index}. {item['label']}")

    if st.button(
        "↩️ Undo Last Cleaning",
        use_container_width=True
    ):

        last_change = history.pop()

        st.session_state["cleaning_history"] = history
        st.session_state["cleaned_df"] = last_change["data"]
        st.session_state.pop("auto_clean_preview", None)

        log_activity(
            "data_cleaning",
            {
                "operation": "Undo Cleaning",
                "restored_operation": last_change["label"]
            }
        )

        st.success("Last cleaning operation undone.")
        st.rerun()


# ---------------- RESET DATASET ----------------

if st.button(
    "🔄 Reset to Original Dataset",
    use_container_width=True
):

    st.session_state["cleaned_df"] = original_df.copy()
    st.session_state["cleaning_history"] = []
    st.session_state.pop("auto_clean_preview", None)

    log_activity(
        "data_cleaning",
        {"operation": "Reset to Original Dataset"}
    )

    st.success("Dataset restored to original version.")
    st.rerun()


# ---------------- CLEANED DATA PREVIEW ----------------

st.divider()

st.subheader("👀 Cleaned Dataset Preview")

st.dataframe(
    st.session_state["cleaned_df"].head(10),
    use_container_width=True,
    hide_index=True
)


# ---------------- DOWNLOAD ----------------

st.download_button(
    "⬇️ Download Cleaned Dataset",
    data=st.session_state["cleaned_df"].to_csv(
        index=False
    ).encode("utf-8"),
    file_name="cleaned_dataset.csv",
    mime="text/csv",
    use_container_width=True
)
