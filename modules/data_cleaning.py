
import pandas as pd


def get_missing_values(df):
    return df.isnull().sum()


def remove_missing_values(df):
    return df.dropna().copy()


def fill_missing_values(df):
    cleaned = df.copy()

    for column in cleaned.columns:
        if not cleaned[column].isnull().any():
            continue

        if pd.api.types.is_numeric_dtype(cleaned[column]):
            median = cleaned[column].median()

            if pd.notna(median):
                cleaned[column] = cleaned[column].fillna(median)

        else:
            mode = cleaned[column].mode(dropna=True)

            if not mode.empty:
                cleaned[column] = cleaned[column].fillna(mode.iloc[0])

    return cleaned


def remove_duplicates(df):
    return df.drop_duplicates().copy()


def get_outlier_bounds(series):
    numeric = pd.to_numeric(series, errors="coerce").dropna()

    if len(numeric) < 4:
        return None

    q1 = numeric.quantile(0.25)
    q3 = numeric.quantile(0.75)
    iqr = q3 - q1

    if iqr == 0:
        return None

    return {
        "lower": q1 - (1.5 * iqr),
        "upper": q3 + (1.5 * iqr)
    }


def detect_outliers(df):
    results = {}

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:
        bounds = get_outlier_bounds(df[column])

        if bounds is None:
            continue

        count = (
            (df[column] < bounds["lower"]) |
            (df[column] > bounds["upper"])
        ).sum()

        results[column] = {
            "outliers": int(count),
            "lower_bound": float(bounds["lower"]),
            "upper_bound": float(bounds["upper"])
        }

    return results


def handle_outliers(df, columns, method="Cap"):
    cleaned = df.copy()

    for column in columns:
        bounds = get_outlier_bounds(cleaned[column])

        if bounds is None:
            continue

        if method == "Cap":
            cleaned[column] = cleaned[column].clip(
                lower=bounds["lower"],
                upper=bounds["upper"]
            )

        elif method == "Remove Rows":
            cleaned = cleaned[
                (cleaned[column] >= bounds["lower"]) &
                (cleaned[column] <= bounds["upper"])
            ].copy()

    return cleaned


def convert_column_type(df, column, target_type):
    cleaned = df.copy()

    if target_type == "Numeric":
        cleaned[column] = pd.to_numeric(
            cleaned[column],
            errors="coerce"
        )

    elif target_type == "Datetime":
        cleaned[column] = pd.to_datetime(
            cleaned[column],
            errors="coerce"
        )

    elif target_type == "Text":
        cleaned[column] = cleaned[column].astype("string")

    return cleaned


def auto_clean(df):
    cleaned = fill_missing_values(df)
    cleaned = remove_duplicates(cleaned)

    numeric_columns = cleaned.select_dtypes(
        include="number"
    ).columns.tolist()

    cleaned = handle_outliers(
        cleaned,
        numeric_columns,
        method="Cap"
    )

    return cleaned


def get_cleaning_summary(original_df, cleaned_df):
    return {
        "Original Rows": len(original_df),
        "Cleaned Rows": len(cleaned_df),
        "Removed Rows": len(original_df) - len(cleaned_df),
        "Original Columns": original_df.shape[1],
        "Cleaned Columns": cleaned_df.shape[1],
        "Original Missing Values": int(
            original_df.isnull().sum().sum()
        ),
        "Remaining Missing Values": int(
            cleaned_df.isnull().sum().sum()
        ),
        "Original Duplicates": int(
            original_df.duplicated().sum()
        ),
        "Remaining Duplicates": int(
            cleaned_df.duplicated().sum()
        )
    }
