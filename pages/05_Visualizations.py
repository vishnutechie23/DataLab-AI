
import streamlit as st

from utils.Style import apply_custom_css
from utils.auth import require_auth
from utils.api_client import log_activity

from modules.data_loader import get_active_dataframe
from modules.visualization import (
    create_histogram,
    create_bar_chart,
    create_line_chart,
    create_scatter_plot,
    create_box_plot
)

require_auth()
apply_custom_css()

st.title("📈 Data Visualizations")
st.caption("Build, customize and explore interactive charts.")

st.divider()

df = get_active_dataframe()

if df is None:
    st.warning("Please upload a dataset first.")
    st.stop()

numeric_cols = df.select_dtypes(include="number").columns.tolist()

categorical_cols = df.select_dtypes(
    include=["object", "category"]
).columns.tolist()

# Chart Builder
st.subheader("⚙️ Chart Builder")

chart_type = st.selectbox(
    "Select Chart Type",
    [
        "Histogram",
        "Bar Chart",
        "Line Chart",
        "Scatter Plot",
        "Box Plot"
    ]
)

fig = None
chart_details = {}

if chart_type == "Histogram":

    if not numeric_cols:
        st.warning("No numerical columns available.")
        st.stop()

    column = st.selectbox("Select Numerical Column", numeric_cols)

    fig = create_histogram(df, column)

    chart_details = {
        "chart_type": chart_type,
        "column": column
    }

elif chart_type == "Bar Chart":

    if not categorical_cols:
        st.warning("No categorical columns available.")
        st.stop()

    x_col = st.selectbox("Select Category", categorical_cols)

    if numeric_cols:

        y_col = st.selectbox("Select Numerical Value", numeric_cols)

        aggregation = st.selectbox(
            "Select Aggregation",
            ["Sum", "Mean", "Count"]
        )

        fig = create_bar_chart(df, x_col, y_col, aggregation)

        chart_details = {
            "chart_type": chart_type,
            "x_column": x_col,
            "y_column": y_col,
            "aggregation": aggregation
        }

    else:
        fig = create_bar_chart(df, x_col)

        chart_details = {
            "chart_type": chart_type,
            "x_column": x_col
        }

elif chart_type in ["Line Chart", "Scatter Plot"]:

    if len(numeric_cols) < 2:
        st.warning("At least two numerical columns are required.")
        st.stop()

    col1, col2 = st.columns(2)

    with col1:
        x_col = st.selectbox("X Axis", numeric_cols)

    y_options = [col for col in numeric_cols if col != x_col]

    with col2:
        y_col = st.selectbox("Y Axis", y_options)

    if chart_type == "Line Chart":
        fig = create_line_chart(df, x_col, y_col)
    else:
        fig = create_scatter_plot(df, x_col, y_col)

    chart_details = {
        "chart_type": chart_type,
        "x_column": x_col,
        "y_column": y_col
    }

elif chart_type == "Box Plot":

    if not numeric_cols:
        st.warning("No numerical columns available.")
        st.stop()

    y_col = st.selectbox("Numerical Column", numeric_cols)

    x_col = st.selectbox(
        "Group By (Optional)",
        ["None"] + categorical_cols
    )

    fig = create_box_plot(
        df,
        None if x_col == "None" else x_col,
        y_col
    )

    chart_details = {
        "chart_type": chart_type,
        "x_column": None if x_col == "None" else x_col,
        "y_column": y_col
    }

# Generated Chart
if fig is not None:

    st.divider()

    st.subheader("📊 Generated Visualization")

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#101D32",
        plot_bgcolor="#1A2B45",
        font=dict(
            color="#FFFFFF",
            family="Arial"
        ),
        title_font=dict(
            size=20,
            color="#FFFFFF"
        ),
        margin=dict(l=40, r=30, t=60, b=40)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Activity Logging
    chart_signature = (
        st.session_state.get("upload_id"),
        st.session_state.get("file_name"),
        tuple(sorted(chart_details.items()))
    )

    if st.session_state.get("last_logged_chart") != chart_signature:

        activity_saved = log_activity(
            "visualization",
            {
                "filename": st.session_state.get("file_name"),
                **chart_details
            }
        )

        if activity_saved:
            st.session_state["last_logged_chart"] = chart_signature

    st.divider()

    st.subheader("⬇️ Export Visualization")

    chart_html = fig.to_html(
        full_html=True,
        include_plotlyjs=True
    )

    st.download_button(
        "Download Interactive Chart",
        data=chart_html,
        file_name="datalab_visualization.html",
        mime="text/html"
    )
