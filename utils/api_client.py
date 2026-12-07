
import os
import requests
import streamlit as st

API_BASE_URL = os.getenv("DATALAB_API_URL")

if not API_BASE_URL:
    try:
        API_BASE_URL = st.secrets["DATALAB_API_URL"]
    except Exception:
        API_BASE_URL = "http://127.0.0.1:8000"

API_BASE_URL = API_BASE_URL.rstrip("/")


def api_request(method, endpoint, **kwargs):
    url = f"{API_BASE_URL}{endpoint}"

    timeout = kwargs.pop("timeout", 30)

    try:
        response = requests.request(
            method=method,
            url=url,
            timeout=timeout,
            **kwargs
        )
        return response

    except requests.RequestException:
        return None


def log_activity(action, details=None):
    token = st.session_state.get("access_token")

    if not token:
        return False

    response = api_request(
        "POST",
        "/activity/log",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "action": action,
            "details": details or {}
        }
    )

    return response is not None and response.status_code == 200
