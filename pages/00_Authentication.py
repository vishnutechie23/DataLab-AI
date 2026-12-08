
import streamlit as st

from utils.Style import apply_custom_css
from utils.api_client import api_request

st.set_page_config(
    page_title="Authentication | DataLab AI",
    page_icon="🔐",
    layout="centered"
)

apply_custom_css()

st.title("🔐 DataLab AI")
st.caption("Sign in or create your account to continue.")


def show_api_error(response, default_message):
    """Safely display API errors, even when response is not JSON."""
    try:
        error_data = response.json()

        if isinstance(error_data, dict):
            message = error_data.get("detail", default_message)
        else:
            message = default_message

    except ValueError:
        message = (
            f"Server returned an unexpected response "
            f"(HTTP {response.status_code}). "
            "Please try again later."
        )

    st.error(str(message))


login_tab, signup_tab = st.tabs(["Login", "Sign Up"])


# ---------------- LOGIN ----------------
with login_tab:
    st.subheader("Welcome Back")

    with st.form("login_form"):
        identifier = st.text_input(
            "Username or Email",
            placeholder="Enter username or email"
        )

        password = st.text_input(
            "Password",
            type="password"
        )

        login_submit = st.form_submit_button(
            "Login",
            use_container_width=True
        )

    if login_submit:
        if not identifier.strip() or not password:
            st.error("Please enter username/email and password.")

        else:
            response = api_request(
                "POST",
                "/auth/login",
                json={
                    "identifier": identifier.strip(),
                    "password": password
                }
            )

            if response is None:
                st.error("Unable to connect to the server.")

            elif response.status_code == 200:
                try:
                    result = response.json()

                    st.session_state["access_token"] = result["access_token"]
                    st.session_state["user"] = result["user"]
                    st.session_state["authenticated"] = True

                    st.success("Login successful!")
                    st.switch_page("pages/01_Dashboard.py")

                except (ValueError, KeyError, TypeError):
                    st.error("Invalid response received from the server.")

            else:
                show_api_error(response, "Login failed.")


# ---------------- SIGN UP ----------------
with signup_tab:
    st.subheader("Create Account")

    with st.form("signup_form"):
        full_name = st.text_input("Full Name")
        username = st.text_input("Username")
        email = st.text_input("Email")

        new_password = st.text_input(
            "Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        signup_submit = st.form_submit_button(
            "Create Account",
            use_container_width=True
        )

    if signup_submit:
        if not all([
            full_name.strip(),
            username.strip(),
            email.strip(),
            new_password,
            confirm_password
        ]):
            st.error("Please fill in all fields.")

        elif new_password != confirm_password:
            st.error("Passwords do not match.")

        else:
            response = api_request(
                "POST",
                "/auth/register",
                json={
                    "full_name": full_name.strip(),
                    "username": username.strip(),
                    "email": email.strip(),
                    "password": new_password,
                    "confirm_password": confirm_password
                }
            )

            if response is None:
                st.error("Unable to connect to the server.")

            elif response.status_code == 201:
                st.success(
                    "Account created successfully! Please login."
                )

            else:
                show_api_error(response, "Registration failed.")
