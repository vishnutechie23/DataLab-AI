
import pandas as pd


def get_missing_values(df):
    return df.isnull().sum()


def remove_missing_values(df):
    return df.dropna().copy()


def fill_missing_values(df):
    cleaned = df.copy()

    for column in cleaned.columns:

        if cleaned[column].isnull().any():

            if pd.api.types.is_numeric_dtype(cleaned[column]):
                median = cleaned[column].median()
                cleaned[column] = cleaned[column].fillna(median)

            else:
                mode = cleaned[column].mode()

                if not mode.empty:
                    cleaned[column] = cleaned[column].fillna(mode[0])

    return cleaned


def remove_duplicates(df):
    return df.drop_duplicates().copy()


def get_cleaning_summary(original_df, cleaned_df):
    return {
        "Original Rows": len(original_df),
        "Cleaned Rows": len(cleaned_df),
        "Removed Rows": len(original_df) - len(cleaned_df),
        "Original Missing Values": int(original_df.isnull().sum().sum()),
        "Remaining Missing Values": int(cleaned_df.isnull().sum().sum()),
        "Remaining Duplicates": int(cleaned_df.duplicated().sum())
    }
