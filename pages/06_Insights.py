
import streamlit as st
import plotly.express as px

from utils.Style import apply_custom_css
from utils.auth import require_auth
from utils.api_client import log_activity

from modules.data_loader import get_active_dataframe
from modules.insights import (
    get_data_quality_insights,
    get_numerical_insights,
    get_categorical_insights,
    get_highest_correlation
)

require_auth()
apply_custom_css()

st.title("💡 Automated Insights")
st.caption("Discover important patterns and trends in your dataset.")

st.divider()

df = get_active_dataframe()

if df is None:
    st.warning("Please upload a dataset first.")
    st.stop()

# Dataset Health
st.subheader("❤️ Dataset Health")

quality = get_data_quality_insights(df)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Missing Values",
        f"{quality['Total Missing Values']:,}"
    )

with col2:
    st.metric(
        "Data Completeness",
        f"{quality['Data Completeness']:.2f}%"
    )

with col3:
    st.metric(
        "Duplicate Rows",
        f"{quality['Duplicate Rows']:,}"
    )

st.write("Data Completeness Progress")
st.progress(quality["Data Completeness"] / 100)

st.divider()

# Numerical Insights
st.subheader("🔢 Numerical Insights")

numeric_cols = df.select_dtypes(include="number").columns.tolist()

selected_column = None
numerical_insights = None

if numeric_cols:

    selected_column = st.selectbox(
        "Select Numerical Column",
        numeric_cols
    )

    numerical_insights = get_numerical_insights(
        df, selected_column
    )

    if numerical_insights:

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Average",
                f"{numerical_insights['Average']:,.2f}"
            )

        with col2:
            st.metric(
                "Median",
                f"{numerical_insights['Median']:,.2f}"
            )

        with col3:
            st.metric(
                "Minimum",
                f"{numerical_insights['Minimum']:,.2f}"
            )

        with col4:
            st.metric(
                "Maximum",
                f"{numerical_insights['Maximum']:,.2f}"
            )

        st.info(
            f"Standard Deviation: "
            f"{numerical_insights['Standard Deviation']:,.2f}"
        )

    else:
        st.info("No valid numerical values available.")

else:
    st.info("No numerical columns found.")

st.divider()

# Categorical Insights
st.subheader("🏷️ Categorical Insights")

categorical_cols = df.select_dtypes(
    include=["object", "category"]
).columns.tolist()

category_column = None
top_categories = None

if categorical_cols:

    category_column = st.selectbox(
        "Select Categorical Column",
        categorical_cols
    )

    top_categories = get_categorical_insights(
        df, category_column
    )

    if not top_categories.empty:

        col1, col2 = st.columns([3, 2])

        with col1:
            st.markdown("#### Top 5 Categories")

            st.dataframe(
                top_categories.rename("Count").reset_index(),
                use_container_width=True,
                hide_index=True
            )

        with col2:
            fig = px.bar(
                x=top_categories.values,
                y=top_categories.index.astype(str),
                orientation="h",
                labels={"x": "Count", "y": category_column},
                title="Category Distribution",
                template="plotly_dark",
                color_discrete_sequence=["#00C9DB"]
            )

            fig.update_layout(
                paper_bgcolor="#101D32",
                plot_bgcolor="#1A2B45",
                font_color="#FFFFFF",
                yaxis={"categoryorder": "total ascending"}
            )

            st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No categorical values available.")

else:
    st.info("No categorical columns found.")

st.divider()

# Correlation Analysis
st.subheader("🔗 Correlation Analysis")

correlation = get_highest_correlation(df)

if correlation:

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Highest Correlation",
            f"{correlation['Correlation']:.3f}"
        )

    with col2:
        st.write("**Related Columns**")
        st.write(
            f"{correlation['Column 1']} ↔ "
            f"{correlation['Column 2']}"
        )

else:
    st.info(
        "At least two numerical columns with valid "
        "correlation values are required."
    )

# Activity Logging
insights_signature = (
    st.session_state.get("upload_id"),
    st.session_state.get("file_name"),
    df.shape[0],
    df.shape[1]
)

if st.session_state.get("insights_logged_signature") != insights_signature:

    activity_saved = log_activity(
        "insights",
        {
            "filename": st.session_state.get("file_name"),
            "total_rows": int(df.shape[0]),
            "total_columns": int(df.shape[1]),
            "numerical_column_selected": selected_column,
            "categorical_column_selected": category_column,
            "correlation_available": correlation is not None
        }
    )

    if activity_saved:
        st.session_state["insights_logged_signature"] = insights_signature
