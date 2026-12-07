
import pandas as pd


def format_number(value):
    return f"{value:,.0f}"


def format_percentage(value):
    return f"{value:.2f}%"


def get_file_extension(filename):
    return filename.rsplit(".", 1)[-1].lower()


def validate_dataframe(df):
    if df is None:
        return False

    if not isinstance(df, pd.DataFrame):
        return False

    if df.empty:
        return False

    return True


def get_file_size(size_in_bytes):

    if size_in_bytes < 1024:
        return f"{size_in_bytes} B"

    elif size_in_bytes < 1024 ** 2:
        return f"{size_in_bytes / 1024:.2f} KB"

    else:
        return f"{size_in_bytes / (1024 ** 2):.2f} MB"
