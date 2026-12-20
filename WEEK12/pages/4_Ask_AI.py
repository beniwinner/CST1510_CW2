
"""
4_Ask_AI.py - Quake Watch AI Data Assistant.

Allows authenticated users to ask questions about
the earthquake dataset using an AI provider.
"""

import os
import pandas as pd
import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Quake Watch | Ask AI",
    page_icon="🤖",
    layout="wide"
)

require_login()


# --------------------------------------------------
# 2. API KEY CONFIGURATION
# --------------------------------------------------

def find_api_key():
    """Retrieve the AI API key securely."""

    key = os.environ.get("AI_API_KEY")

    if key:
        return key

    try:
        return st.secrets["AI_API_KEY"]

    except Exception:
        return None


# --------------------------------------------------
# 3. DATABASE ACCESS
# --------------------------------------------------

def load_dataset():
    """Load earthquake records and safely close the connection."""

    conn = connect_database()

    try:
        return get_all_records(conn)

    finally:
        conn.close()


try:
    df = load_dataset()

except Exception as error:
    st.error(f"Could not load earthquake data: {error}")
    st.stop()


if df.empty:
    st.info(
        "The earthquake database is currently empty. "
        "Run `python load_data.py` to load the dataset."
    )
    st.stop()


# --------------------------------------------------
# 4. CUSTOM PRESENTATION
# --------------------------------------------------

st.html("""
<style>

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background-color: #101B2D;
    border-right: 1px solid #263B53;
}

.ai-hero {
    background: linear-gradient(115deg, #14243A, #10313B);
    border: 1px solid #29465A;
    border-radius: 18px;
    padding: 32px;
    margin-bottom: 25px;
}

.ai-kicker {
    color: #20C7B7;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 12px;
}

.ai-heading {
    color: #F1F6FC;
    font-size: 2.1rem;
    font-weight: 800;
    margin-bottom: 12px;
}

.ai-description {
    color: #B4C3D6;
    font-size: 1rem;
    line-height: 1.7;
}

.section-label {
    color: #20C7B7;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 1.7px;
    margin-bottom: 8px;
}

[data-testid="stMetric"] {
    background: #142033;
    border: 1px solid #293B53;
    border-radius: 13px;
    padding: 16px;
}

[data-testid="stChatMessage"] {
    border: 1px solid #293B53;
    border-radius: 14px;
    padding: 15px;
    margin-bottom: 12px;
}

.ai-note {
    background: #142033;
    border: 1px solid #293B53;
    border-radius: 13px;
    padding: 17px;
    color: #B4C3D6;
    line-height: 1.7;
}

.ai-footer {
    color: #8294AA;
    text-align: center;
    font-size: 0.8rem;
    padding-top: 25px;
}

</style>
""")


# --------------------------------------------------
# 5. PAGE HEADER
# --------------------------------------------------

st.html("""
<div class="ai-hero">
    <div class="ai-kicker">INTELLIGENT DATA ANALYSIS</div>
    <div class="ai-heading">
        🤖 Quake Watch AI Assistant
    </div>
    <div class="ai-description">
        Explore earthquake data through conversation.
        Ask questions about magnitude, depth, tsunami activity,
        earthquake locations and historical patterns.
    </div>
</div>
""")


# --------------------------------------------------
# 6. DATASET OVERVIEW
# --------------------------------------------------

st.html('<div class="section-label">DATASET CONTEXT</div>')

st.subheader("Your Earthquake Dataset")

total_records = len(df)

average_magnitude = pd.to_numeric(
    df["mag"], errors="coerce"
).mean()

highest_magnitude = pd.to_numeric(
    df["mag"], errors="coerce"
).max()

tsunami_events = (
    pd.to_numeric(df["tsunami"], errors="coerce") == 1
).sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total earthquakes", f"{total_records:,}")

col2.metric(
    "Average magnitude",
    f"{average_magnitude:.2f}"
    if pd.notna(average_magnitude) else "N/A"
)

col3.metric(
    "Highest magnitude",
    f"{highest_magnitude:.2f}"
    if pd.notna(highest_magnitude) else "N/A"
)

col4.metric("Tsunami events", f"{tsunami_events:,}")


st.divider()


# --------------------------------------------------
# 7. AI CONFIGURATION
# --------------------------------------------------

st.html('<div class="section-label">AI CONFIGURATION</div>')

config_col1, config_col2 = st.columns(2)

config_col1.write(f"**AI provider:** {AI_PROVIDER.upper()}")

config_col2.write("**Data source:** SQLite earthquake database")

api_key = find_api_key()

if not api_key:

    st.warning(
        "The AI API key has not been configured. "
        "Add AI_API_KEY to your environment variables or "
        ".streamlit/secrets.toml before using the assistant."
    )

    st.info(
        "Keep your API key private. Never upload your "
        "secrets.toml file to GitHub."
    )

    st.stop()


st.divider()


# --------------------------------------------------
# 8. CHAT SESSION
# --------------------------------------------------

if "chat" not in st.session_state:
    st.session_state["chat"] = []


# --------------------------------------------------
# 9. SUGGESTED QUESTIONS
# --------------------------------------------------

st.html('<div class="section-label">GET STARTED</div>')

st.subheader("Suggested Questions")

st.caption(
    "Choose a question below or type your own."
)

suggestions = [
    "What is the average earthquake magnitude?",
    "Which earthquake had the highest magnitude?",
    "How many earthquakes triggered tsunami alerts?",
    "What are the main earthquake depth patterns?"
]

suggestion_columns = st.columns(2)

for index, suggestion in enumerate(suggestions):

    with suggestion_columns[index % 2]:

        if st.button(
            suggestion,
            key=f"suggestion_{index}",
            use_container_width=True
        ):

            st.session_state["pending_question"] = suggestion


# --------------------------------------------------
# 10. CONVERSATION HISTORY
# --------------------------------------------------

st.divider()

st.html('<div class="section-label">AI CONVERSATION</div>')

chat_col1, chat_col2 = st.columns([4, 1])

with chat_col1:
    st.subheader("Ask about your earthquake data")

with chat_col2:

    if st.button(
        "🗑️ Clear chat",
        use_container_width=True
    ):

        st.session_state["chat"] = []
        st.session_state.pop("pending_question", None)
        st.rerun()


# Display previous messages.

for message in st.session_state["chat"]:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# --------------------------------------------------
# 11. PROCESS QUESTIONS
# --------------------------------------------------

question = st.chat_input(
    "Ask a question about the earthquake dataset..."
)

# Process a suggested question if one was selected.
if not question:
    question = st.session_state.pop(
        "pending_question",
        None
    )
else:
    st.session_state.pop("pending_question", None)


if question:

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Analysing earthquake data..."):

            try:

                answer = ask_ai(
                    question,
                    df,
                    api_key,
                    st.session_state["chat"]
                )

                if not answer:
                    answer = (
                        "I could not generate a response. "
                        "Please try asking another question."
                    )

                st.markdown(answer)

                st.session_state["chat"].extend([
                    {
                        "role": "user",
                        "content": question
                    },
                    {
                        "role": "assistant",
                        "content": answer
                    }
                ])

            except Exception as error:

                st.error(
                    "The AI assistant could not process "
                    f"your question: {error}"
                )


# --------------------------------------------------
# 12. INFORMATION PANEL
# --------------------------------------------------

st.divider()

st.html("""
<div class="ai-note">
    <strong>About Quake Watch AI</strong>
    <br><br>
    The AI assistant uses the earthquake dataset available
    in the application to help users explore and understand
    earthquake information.
    <br><br>
    AI-generated responses should be treated as analytical
    assistance and checked against the underlying data.
</div>
""")


# --------------------------------------------------
# 13. FOOTER
# --------------------------------------------------

st.html("""
<div class="ai-footer">
    <strong>QUAKE WATCH</strong>
    <br><br>
    CST1510 Coursework 2 | AI-Powered Earthquake Analysis
</div>
""")
