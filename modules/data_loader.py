
import streamlit as st


def get_active_dataframe():

    cleaned_df = st.session_state.get("cleaned_df")

    if cleaned_df is not None:
        return cleaned_df

    return st.session_state.get("df")


def get_original_dataframe():

    return st.session_state.get("df")


def get_uploaded_filename():

    return st.session_state.get("file_name", "Uploaded Dataset")
