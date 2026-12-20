
"""
session.py - Manage user login sessions and permissions.
"""

import streamlit as st


def init_session():
    """Initialise the session variables."""

    defaults = {
        "logged_in": False,
        "username": "",
        "role": "user"
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def log_in(username, role="user"):
    """Store the logged-in user's details."""

    if role not in ("user", "admin"):
        role = "user"

    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role


def log_out():
    """Clear the user's session and log them out."""

    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = "user"


def require_login():
    """Prevent users from accessing pages without logging in."""

    if not st.session_state.get("logged_in", False):
        st.warning(
            "Please log in first. Go to the Home page to access your account."
        )
        st.stop()


def require_admin():
    """Allow only authenticated administrators to perform admin operations."""

    require_login()

    if st.session_state.get("role") != "admin":
        st.error(
            "Access denied. Administrator privileges are required."
        )
        st.stop()
