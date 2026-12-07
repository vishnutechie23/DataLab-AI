
import os
import requests

API_BASE_URL = os.getenv(
    "DATALAB_API_URL",
    "http://127.0.0.1:8000"
)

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
    import streamlit as st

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
