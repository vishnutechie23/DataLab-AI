
import plotly.express as px


def create_histogram(df, column):
    return px.histogram(
        df,
        x=column,
        title=f"Distribution of {column}",
        template="plotly_dark"
    )


def create_bar_chart(df, x_column, y_column=None, aggregation="Count"):

    if y_column is None:
        chart_data = df[x_column].value_counts().reset_index()
        chart_data.columns = [x_column, "Count"]

        return px.bar(
            chart_data,
            x=x_column,
            y="Count",
            title=f"Count by {x_column}",
            template="plotly_dark"
        )

    if aggregation == "Sum":
        chart_data = df.groupby(x_column)[y_column].sum().reset_index()

    elif aggregation == "Mean":
        chart_data = df.groupby(x_column)[y_column].mean().reset_index()

    else:
        chart_data = df.groupby(x_column)[y_column].count().reset_index()

    return px.bar(
        chart_data,
        x=x_column,
        y=y_column,
        title=f"{aggregation} of {y_column} by {x_column}",
        template="plotly_dark"
    )


def create_line_chart(df, x_column, y_column):
    return px.line(
        df,
        x=x_column,
        y=y_column,
        title=f"{y_column} vs {x_column}",
        template="plotly_dark"
    )


def create_scatter_plot(df, x_column, y_column):
    return px.scatter(
        df,
        x=x_column,
        y=y_column,
        title=f"{y_column} vs {x_column}",
        template="plotly_dark"
    )


def create_box_plot(df, x_column, y_column):
    return px.box(
        df,
        x=x_column,
        y=y_column,
        title=f"Distribution of {y_column}",
        template="plotly_dark"
    )
