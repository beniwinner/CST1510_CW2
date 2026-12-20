
"""
tests/test_project.py

Automated tests for the earthquake monitoring application.

Run from the main CST1510_CW2 folder:
python -m pytest
"""

import pandas as pd

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.records import (
    add_record,
    count_records,
    delete_record,
    get_all_records,
    search_records,
    update_record,
)
from app_model.schema import create_user_table
from app_model.users import (
    get_user,
    login_user,
    register_user,
)


# -------------------- Test database setup --------------------

def make_db(tmp_path):
    """Create a fresh temporary database for each test."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    """Create a small sample records table."""
    conn = make_db(tmp_path)

    pd.DataFrame({
        "name": ["a", "b"],
        "score": [1.0, 2.0]
    }).to_sql("records", conn, index=False)

    return conn


# -------------------- User authentication tests --------------------

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)

    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True

    conn.close()


def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)

    register_user(conn, "anna", "longenough1")

    assert login_user(conn, "anna", "not-the-password")[0] is False

    conn.close()


def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)

    register_user(conn, "anna", "longenough1")

    assert register_user(conn, "ANNA", "longenough1")[0] is False

    conn.close()


def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = make_db(tmp_path)

    register_user(conn, "anna", "longenough1")

    assert "longenough1" not in get_user(conn, "anna")[2]

    conn.close()


# -------------------- Record management tests --------------------

def test_add_update_delete(tmp_path):
    conn = make_records(tmp_path)

    add_record(conn, {"name": "c", "score": 3.0})

    assert count_records(conn) == 3

    update_record(conn, 1, "score", 9.0)

    assert get_all_records(conn).iloc[0]["score"] == 9.0

    delete_record(conn, 1)

    assert count_records(conn) == 2

    conn.close()


def test_search_finds_a_known_row(tmp_path):
    conn = make_records(tmp_path)

    assert len(search_records(conn, "name", "a")) == 1

    conn.close()


def test_unknown_column_is_blocked(tmp_path):
    conn = make_records(tmp_path)

    try:
        search_records(conn, "score; DROP TABLE records", "x")
        assert False, "An invalid column should raise ValueError"
    except ValueError:
        pass

    conn.close()


# -------------------- AI summary tests --------------------

def test_summary_mentions_rows_and_columns():
    text = build_data_summary(
        pd.DataFrame({"x": [1, 2, 3]})
    )

    assert "3 records" in text
    assert "x" in text


def test_summary_counts_the_categories():
    text = build_data_summary(
        pd.DataFrame({"kind": ["cat", "cat", "dog"]})
    )

    assert "cat: 2" in text
    assert "dog: 1" in text


def test_summary_counts_binary_tsunami_flags():
    df = pd.DataFrame({
        "mag": [4.2, 5.1, 3.8],
        "tsunami": [0, 1, 1]
    })

    text = build_data_summary(df)

    assert "2 records flagged" in text
    assert "1 not flagged" in text


# -------------------- AI response tests --------------------

class FakeClient:
    """Simulate an AI client without making an internet request."""

    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]

        message = type(
            "Message", (), {"content": "fake answer"}
        )()

        choice = type(
            "Choice", (), {"message": message}
        )()

        return type(
            "Response", (), {"choices": [choice]}
        )()


def test_ask_ai_sends_question_and_returns_answer():
    client = FakeClient()

    answer = ask_ai(
        "How many records?",
        pd.DataFrame({"x": [1, 2]}),
        client=client
    )

    assert answer == "fake answer"

    assert client.sent[-1] == {
        "role": "user",
        "content": "How many records?"
    }


def test_ask_ai_without_key_does_not_crash():
    answer = ask_ai(
        "Hello",
        pd.DataFrame({"x": [1]})
    )

    assert "No API key" in answer
