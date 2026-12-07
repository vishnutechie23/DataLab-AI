
import pandas as pd


def get_data_quality_insights(df):

    total_cells = df.shape[0] * df.shape[1]
    missing_values = int(df.isnull().sum().sum())

    completeness = (
        (total_cells - missing_values) / total_cells * 100
        if total_cells else 100
    )

    return {
        "Total Missing Values": missing_values,
        "Data Completeness": round(completeness, 2),
        "Duplicate Rows": int(df.duplicated().sum())
    }


def get_numerical_insights(df, column):

    series = df[column].dropna()

    if series.empty:
        return None

    return {
        "Average": round(series.mean(), 2),
        "Median": round(series.median(), 2),
        "Minimum": round(series.min(), 2),
        "Maximum": round(series.max(), 2),
        "Standard Deviation": round(series.std(), 2)
    }


def get_categorical_insights(df, column, limit=5):

    return df[column].value_counts().head(limit)


def get_highest_correlation(df):

    numeric_df = df.select_dtypes(include="number")

    if numeric_df.shape[1] < 2:
        return None

    correlation = numeric_df.corr()

    pairs = correlation.abs().where(
        ~pd.DataFrame(
            [[i == j for j in range(len(correlation.columns))]
             for i in range(len(correlation.columns))],
            index=correlation.index,
            columns=correlation.columns
        )
    )

    if pairs.isna().all().all():
        return None

    first_pair = pairs.stack().idxmax()

    return {
        "Column 1": first_pair[0],
        "Column 2": first_pair[1],
        "Correlation": round(
            correlation.loc[first_pair[0], first_pair[1]], 3
        )
    }
