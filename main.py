
"""
main.py - Week 11: Earthquake Monitoring System.

Professional home page with authentication,
account management and application overview.

Run with:
python -m streamlit run main.py
"""

import sqlite3
from pathlib import Path

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.records import count_records, load_csv
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Earthquake Monitoring System",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_session()


# --------------------------------------------------
# 2. CUSTOM CSS
# --------------------------------------------------

st.html("""
<style>

.block-container {
    max-width: 1350px;
    padding-top: 2.5rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background-color: #101B2D;
    border-right: 1px solid #26364B;
}

h1, h2, h3 {
    letter-spacing: -0.5px;
}

.hero-section {
    background:
        radial-gradient(
            circle at 90% 15%,
            rgba(32, 199, 183, 0.18),
            transparent 35%
        ),
        linear-gradient(120deg, #14243A, #0F1B2D);
    border: 1px solid #263D54;
    border-radius: 20px;
    padding: 42px 40px;
    margin-bottom: 32px;
}

.hero-kicker {
    color: #20C7B7;
    font-size: 0.82rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 15px;
}

.hero-title {
    color: #F1F6FC;
    font-size: 2.7rem;
    font-weight: 800;
    line-height: 1.15;
    margin-bottom: 18px;
}

.hero-description {
    color: #B4C3D6;
    font-size: 1.05rem;
    line-height: 1.8;
    max-width: 780px;
}

.hero-tag {
    display: inline-block;
    color: #20C7B7;
    border: 1px solid rgba(32, 199, 183, 0.4);
    background: rgba(32, 199, 183, 0.08);
    border-radius: 30px;
    padding: 8px 15px;
    font-size: 0.78rem;
    font-weight: 600;
    margin-top: 18px;
}

.feature-card {
    background: #142033;
    border: 1px solid #293B53;
    border-radius: 15px;
    padding: 23px;
    min-height: 185px;
    margin-bottom: 12px;
}

.feature-icon {
    font-size: 1.9rem;
    margin-bottom: 13px;
}

.feature-title {
    color: #EDF3FA;
    font-size: 1.08rem;
    font-weight: 700;
    margin-bottom: 10px;
}

.feature-description {
    color: #A8B7CC;
    font-size: 0.9rem;
    line-height: 1.6;
}

.section-label {
    color: #20C7B7;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 1.8px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

[data-testid="stMetric"] {
    background: #142033;
    border: 1px solid #293B53;
    border-radius: 13px;
    padding: 18px;
}

[data-testid="stMetricLabel"] {
    color: #A8B7CC;
}

[data-testid="stMetricValue"] {
    color: #EDF3FA;
}

[data-testid="stForm"] {
    background: #142033;
    border: 1px solid #293B53;
    border-radius: 14px;
    padding: 22px;
}

.stButton > button {
    border-radius: 9px;
    font-weight: 600;
    min-height: 43px;
}

.app-footer {
    color: #8294AA;
    font-size: 0.82rem;
    text-align: center;
    padding: 25px 0 10px 0;
}

</style>
""")


# --------------------------------------------------
# 3. DATABASE INITIALISATION
# --------------------------------------------------

conn = None
total_records = 0

try:
    # Connect to the application database
    conn = connect_database()

    # Create the users table if it does not exist
    create_user_table(conn)

    # Locate the earthquake CSV file
    csv_file = Path(__file__).parent / "DATA" / "raw.csv"

    # Check that the CSV file exists
    if not csv_file.exists():
        raise FileNotFoundError(
            f"Earthquake data file not found: {csv_file}"
        )

    # Check whether the records table already exists
    cur = conn.cursor()

    cur.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name = 'records'
    """)

    records_table_exists = cur.fetchone() is not None

    # Create and populate the records table if missing
    if not records_table_exists:
        load_csv(conn, csv_file)

    else:
        # Count the existing earthquake records
        total_records = count_records(conn)

        # Load the CSV if the table is empty
        if total_records == 0:
            load_csv(conn, csv_file)

    # Get the final number of earthquake records
    total_records = count_records(conn)

except (sqlite3.Error, OSError, ValueError) as error:

    st.error(
        f"Database initialisation failed: {error}"
    )

    st.stop()

finally:

    if conn is not None:
        conn.close()


# --------------------------------------------------
# 4. HERO SECTION
# --------------------------------------------------

st.html("""
<div class="hero-section">

    <div class="hero-kicker">
        EARTHQUAKE INTELLIGENCE PLATFORM
    </div>

    <div class="hero-title">
        🌍 Earthquake Monitoring System
    </div>

    <div class="hero-description">
        Monitor seismic activity, explore earthquake records
        and discover insights from global earthquake data
        collected through the United States Geological Survey.
    </div>

    <div class="hero-tag">
        ● &nbsp; USGS DATA PLATFORM
    </div>

</div>
""")


# --------------------------------------------------
# 5. DATASET OVERVIEW
# --------------------------------------------------

st.html('<div class="section-label">SYSTEM OVERVIEW</div>')

st.subheader("Earthquake Database")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Earthquake records", f"{total_records:,}")

with col2:
    st.metric("Data provider", "USGS")

with col3:
    st.metric("Monitoring platform", "Active")


st.divider()


# --------------------------------------------------
# 6. APPLICATION FEATURES
# --------------------------------------------------

st.html('<div class="section-label">PLATFORM CAPABILITIES</div>')

st.subheader("Explore the application")

col1, col2, col3 = st.columns(3)

with col1:
    st.html("""
    <div class="feature-card">
        <div class="feature-icon">🌍</div>
        <div class="feature-title">Data Explorer</div>
        <div class="feature-description">
            Search earthquake locations, apply magnitude
            filters, explore records and download datasets.
        </div>
    </div>
    """)

with col2:
    st.html("""
    <div class="feature-card">
        <div class="feature-icon">📊</div>
        <div class="feature-title">Analytics Dashboard</div>
        <div class="feature-description">
            Examine earthquake magnitude distributions,
            depth patterns, activity over time and statistics.
        </div>
    </div>
    """)

with col3:
    st.html("""
    <div class="feature-card">
        <div class="feature-icon">⚙️</div>
        <div class="feature-title">Record Management</div>
        <div class="feature-description">
            Administrators can create, update and delete
            earthquake records within the database.
        </div>
    </div>
    """)


st.divider()


# --------------------------------------------------
# 7. ACCOUNT MANAGEMENT
# --------------------------------------------------

if st.session_state.get("logged_in", False):

    username = st.session_state.get("username", "User")
    role = st.session_state.get("role", "user")

    st.html('<div class="section-label">ACCOUNT MANAGEMENT</div>')

    st.subheader("Welcome back!")

    st.success(
        f"Welcome back, {username}. You are successfully logged in."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Account", username)

    with col2:
        st.metric("User role", role.title())

    with col3:
        st.metric(
            "Access level",
            "Full access" if role == "admin" else "View only"
        )

    if role == "admin":
        st.info(
            "Administrator access is enabled. "
            "You can manage earthquake records."
        )
    else:
        st.info(
            "You have standard user access. "
            "You can explore and analyse earthquake data."
        )

    if st.button(
        "Log out",
        type="primary",
        use_container_width=True
    ):
        log_out()
        st.rerun()


# --------------------------------------------------
# 8. LOGIN AND REGISTRATION
# --------------------------------------------------

else:

    st.html('<div class="section-label">GET STARTED</div>')

    st.subheader("Access your account")

    st.write(
        "Log in to continue or create an account "
        "to explore the Earthquake Monitoring System."
    )

    login_tab, register_tab = st.tabs(
        ["🔐 Log in", "✦ Create an account"]
    )


    # --------------------------------------------------
    # 8A. LOGIN
    # --------------------------------------------------

    with login_tab:

        st.write("Enter your account credentials.")

        with st.form("login_form"):

            username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            login_submitted = st.form_submit_button(
                "Log in",
                use_container_width=True
            )

        if login_submitted:

            if not username.strip() or not password:
                st.warning(
                    "Please enter both your username and password."
                )

            else:

                conn = None
                login_ok = False
                user = None
                message = "Login failed."

                try:
                    conn = connect_database()

                    login_ok, message = login_user(
                        conn,
                        username.strip(),
                        password
                    )

                    if login_ok:
                        user = get_user(conn, username.strip())

                except sqlite3.Error:
                    st.error("A database error occurred during login.")

                except Exception:
                    st.error("An unexpected login error occurred.")

                finally:
                    if conn is not None:
                        conn.close()

                if login_ok and user is not None:
                    log_in(user[1], user[3])
                    st.rerun()

                elif not login_ok:
                    st.error(message)

                else:
                    st.error("Unable to retrieve your account details.")


    # --------------------------------------------------
    # 8B. REGISTRATION
    # --------------------------------------------------

    with register_tab:

        st.write("Create your account to access the platform.")

        with st.form("register_form"):

            new_name = st.text_input(
                "Choose a username",
                placeholder="Enter a username"
            )

            new_password = st.text_input(
                "Choose a password",
                type="password",
                help="Your password must contain at least 8 characters."
            )

            confirm = st.text_input(
                "Confirm your password",
                type="password"
            )

            register_submitted = st.form_submit_button(
                "Create account",
                use_container_width=True
            )

        if register_submitted:

            if not new_name.strip():
                st.warning("Please enter a username.")

            elif len(new_password) < 8:
                st.warning(
                    "Your password must contain at least 8 characters."
                )

            elif new_password != confirm:
                st.error("The passwords do not match.")

            else:

                conn = None

                try:
                    conn = connect_database()

                    ok, message = register_user(
                        conn,
                        new_name,
                        new_password
                    )

                    if ok:
                        st.success(message)
                        st.info(
                            "Your account has been created. "
                            "You can now log in."
                        )
                    else:
                        st.error(message)

                except sqlite3.Error:
                    st.error(
                        "A database error occurred during registration."
                    )

                except Exception:
                    st.error(
                        "An unexpected registration error occurred."
                    )

                finally:
                    if conn is not None:
                        conn.close()


# --------------------------------------------------
# 9. FOOTER
# --------------------------------------------------

st.divider()

st.html("""
<div class="app-footer">
    <strong>EARTHQUAKE MONITORING SYSTEM</strong>
    <br><br>
    CST1510 Coursework 2
    &nbsp; | &nbsp;
    Data source: United States Geological Survey
</div>
""")
