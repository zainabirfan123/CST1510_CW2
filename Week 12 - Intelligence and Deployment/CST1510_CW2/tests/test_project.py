"""
tests/test_project.py - Week 12: automatic checks that need no internet or API key.

Run from the CST1510_CW2 folder: python -m pytest
"""

import pandas as pd

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.preferences import (
    CHART_TYPES,
    get_user_preferences,
    save_user_preferences,
)
from app_model.records import (
    RecordManager,
    add_record,
    count_records,
    delete_record,
    get_all_records,
    search_records,
    update_record,
)
from app_model.schema import create_user_table
from app_model.users import UserManager, get_user, login_user, register_user


def make_db(tmp_path):
    """Create a fresh database in a temporary folder."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    conn = make_db(tmp_path)
    pd.DataFrame(
        {"name": ["a", "b"], "score": [1.0, 2.0]}
    ).to_sql("records", conn, index=False)
    return conn


# ---- users -----------------------------------------------------------------

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True


def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert register_user(conn, "ANNA", "longenough1")[0] is False


def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert "longenough1" not in get_user(conn, "anna")[2]


def test_user_preferences_default_and_persist(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    user_id = get_user(conn, "anna")[0]

    assert get_user_preferences(conn, user_id) == {
        "preferred_dataset": "IT",
        "dashboard_chart_type": "Bar",
    }
    save_user_preferences(conn, user_id, "Cybersecurity", "Area")
    assert get_user_preferences(conn, user_id) == {
        "preferred_dataset": "Cybersecurity",
        "dashboard_chart_type": "Area",
    }


def test_user_preferences_reject_unknown_values(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    user_id = get_user(conn, "anna")[0]

    try:
        save_user_preferences(conn, user_id, "Unknown", CHART_TYPES[0])
        assert False, "should have rejected the dataset"
    except ValueError:
        pass


# ---- data ------------------------------------------------------------------

def test_add_update_delete(tmp_path):
    conn = make_records(tmp_path)
    add_record(conn, {"name": "c", "score": 3.0})
    assert count_records(conn) == 3
    update_record(conn, 1, "score", 9.0)
    assert get_all_records(conn).iloc[0]["score"] == 9.0
    delete_record(conn, 1)
    assert count_records(conn) == 2


def test_search_finds_a_known_row(tmp_path):
    conn = make_records(tmp_path)
    assert len(search_records(conn, "name", "a")) == 1


def test_manager_classes_support_user_and_record_operations(tmp_path):
    conn = make_records(tmp_path)
    users = UserManager(conn)
    records = RecordManager(conn)

    assert users.register_user("anna", "longenough1")[0] is True
    assert users.login_user("anna", "longenough1")[0] is True
    records.add_record({"name": "c", "score": 3.0})
    assert records.count_records() == 3
    assert records.get_all_records().iloc[-1]["name"] == "c"


def test_unknown_column_is_blocked(tmp_path):
    conn = make_records(tmp_path)
    try:
        search_records(conn, "score; DROP TABLE records", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass


# ---- AI (no network: a fake client stands in) -------------------------------

class FakeClient:
    """Pretend to be the AI client and remember the messages sent."""

    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


def test_summary_mentions_rows_and_columns():
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "x" in text


def test_summary_counts_the_categories():
    text = build_data_summary(pd.DataFrame({"kind": ["cat", "cat", "dog"]}))
    assert "cat: 2" in text and "dog: 1" in text


def test_empty_summary_still_mentions_zero_rows():
    text = build_data_summary(pd.DataFrame({"x": []}))
    assert "0 rows" in text


def test_ask_ai_sends_the_question_and_returns_the_answer():
    client = FakeClient()
    answer = ask_ai(
        "How many rows?",
        pd.DataFrame({"x": [1, 2]}),
        client=client,
    )
    assert answer == "fake answer"
    assert client.sent[-1] == {
        "role": "user",
        "content": "How many rows?",
    }


def test_ask_ai_without_a_key_does_not_crash():
    assert "No API key" in ask_ai("hi", pd.DataFrame({"x": [1]}))
