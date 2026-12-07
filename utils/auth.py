
import streamlit as st

from utils.api_client import api_request


def require_auth():

    if not st.session_state.get("authenticated", False):
        st.warning("Please login to access DataLab AI.")
        st.switch_page("pages/00_Authentication.py")
        st.stop()

    token = st.session_state.get("access_token")

    if not token:
        st.session_state.clear()
        st.switch_page("pages/00_Authentication.py")
        st.stop()

    response = api_request(
        "GET",
        "/users/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    if response is None or response.status_code != 200:
        st.session_state.clear()
        st.error("Your session has expired. Please login again.")
        st.switch_page("pages/00_Authentication.py")
        st.stop()

    user = response.json()

    # Sidebar user information
    st.sidebar.divider()
    st.sidebar.markdown(f"**👤 {user['full_name']}**")
    st.sidebar.caption(user["email"])

    # Logout
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.clear()
        st.switch_page("pages/00_Authentication.py")
        st.stop()

    return user
