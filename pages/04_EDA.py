
import streamlit as st
import pandas as pd
import plotly.express as px

from utils.Style import apply_custom_css
from utils.auth import require_auth
from utils.api_client import log_activity

from modules.eda import (
    get_dataset_summary,
    get_column_information,
    get_statistical_summary,
    get_numerical_columns,
    get_categorical_columns,
    get_top_categories
)

require_auth()
apply_custom_css()

st.title("🔍 Exploratory Data Analysis")
st.caption("Explore dataset structure, statistics and patterns.")

st.divider()

df = st.session_state.get("cleaned_df")

if df is None:
    df = st.session_state.get("df")

if df is None:
    st.warning("Please upload a dataset first.")
    st.stop()

# Dataset Summary
st.subheader("📊 Dataset Overview")

summary = get_dataset_summary(df)

# Log EDA activity once per dataset
eda_signature = (
    st.session_state.get("upload_id"),
    st.session_state.get("file_name"),
    df.shape[0],
    df.shape[1]
)

if st.session_state.get("eda_logged_signature") != eda_signature:

    activity_saved = log_activity(
        "eda",
        {
            "filename": st.session_state.get("file_name"),
            "total_rows": int(df.shape[0]),
            "total_columns": int(df.shape[1]),
            "numerical_columns": int(summary["Numerical Columns"]),
            "categorical_columns": int(summary["Categorical Columns"])
        }
    )

    if activity_saved:
        st.session_state["eda_logged_signature"] = eda_signature

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Records", f"{summary['Total Rows']:,}")

with col2:
    st.metric("Total Columns", summary["Total Columns"])

with col3:
    st.metric("Numerical Columns", summary["Numerical Columns"])

with col4:
    st.metric("Categorical Columns", summary["Categorical Columns"])

st.divider()

# Column Information
st.subheader("📋 Column Information")

column_info = get_column_information(df)

st.dataframe(
    column_info,
    use_container_width=True,
    hide_index=True
)

st.divider()

# Statistical Summary
st.subheader("📈 Statistical Summary")

st.dataframe(
    get_statistical_summary(df),
    use_container_width=True
)

st.divider()

# Individual Column Analysis
st.subheader("🔎 Individual Column Analysis")

selected_column = st.selectbox(
    "Select a column to explore",
    df.columns
)

selected_data = df[selected_column]

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Unique Values", f"{selected_data.nunique():,}")

with col2:
    st.metric("Missing Values", f"{selected_data.isnull().sum():,}")

with col3:
    st.metric("Non-Null Values", f"{selected_data.notnull().sum():,}")

st.write("**Data Type:**", str(selected_data.dtype))

st.divider()

# Column Visualization
st.subheader("📊 Column Distribution")

if selected_column in get_numerical_columns(df):

    chart_data = selected_data.dropna()

    if not chart_data.empty:
        fig = px.histogram(
            chart_data,
            x=selected_column,
            nbins=30,
            title=f"Distribution of {selected_column}",
            template="plotly_dark",
            color_discrete_sequence=["#6C63FF"]
        )

        fig.update_layout(
            paper_bgcolor="#101D32",
            plot_bgcolor="#1A2B45",
            font_color="#FFFFFF"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No valid numerical values available.")

elif selected_column in get_categorical_columns(df):

    top_categories = get_top_categories(
        df,
        selected_column,
        limit=20
    )

    if not top_categories.empty:
        fig = px.bar(
            x=top_categories.values,
            y=top_categories.index.astype(str),
            orientation="h",
            title=f"Top Categories in {selected_column}",
            labels={"x": "Count", "y": selected_column},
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
