
"""
session.py - Week 11: Manage user login sessions.
"""

import streamlit as st


def init_session():
    """Initialise the session variables."""

    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False

    if "username" not in st.session_state:
        st.session_state["username"] = ""

    if "role" not in st.session_state:
        st.session_state["role"] = "user"


def log_in(username, role="user"):
    """Store the logged-in user's details."""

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
