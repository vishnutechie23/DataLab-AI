
import pandas as pd


def get_dataset_summary(df):
    return {
        "Total Rows": len(df),
        "Total Columns": len(df.columns),
        "Numerical Columns": len(df.select_dtypes(include="number").columns),
        "Categorical Columns": len(df.select_dtypes(include=["object", "category"]).columns),
        "Missing Values": int(df.isnull().sum().sum()),
        "Duplicate Rows": int(df.duplicated().sum())
    }


def get_column_information(df):
    return pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Non-Null Values": df.notnull().sum().values,
        "Missing Values": df.isnull().sum().values,
        "Unique Values": df.nunique().values
    })


def get_statistical_summary(df):
    return df.describe(include="all").transpose()


def get_numerical_columns(df):
    return df.select_dtypes(include="number").columns.tolist()


def get_categorical_columns(df):
    return df.select_dtypes(include=["object", "category"]).columns.tolist()


def get_top_categories(df, column, limit=10):
    return df[column].value_counts().head(limit)
