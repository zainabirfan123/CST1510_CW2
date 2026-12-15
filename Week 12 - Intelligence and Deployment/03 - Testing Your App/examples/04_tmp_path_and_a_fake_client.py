"""
TMP_PATH AND A HAND-WRITTEN FAKE
================================

This example teaches two ways to test code without changing real data or
contacting the real AI service:

  tmp_path  A pytest fixture: a brand-new empty folder for each test.
            pytest deletes it after the test.

  FakeClient  A small class with the same attribute path as the real client:
              client.chat.completions.create(...)

Run from the project folder:
  python -m pytest "03 - Testing Your App/examples/04_tmp_path_and_a_fake_client.py" -v
"""

import json


# --- 5. TESTS THAT NEED FILES OR A DATABASE ---------------------------------

def save_notes(path, notes):
    path.write_text(json.dumps(notes))


def load_notes(path):
    if not path.exists():
        return []
    return json.loads(path.read_text())


def test_notes_are_saved_and_loaded(tmp_path):
    """tmp_path supplies a fresh, empty folder for this test."""
    file = tmp_path / "notes.json"

    save_notes(file, ["buy milk"])

    assert load_notes(file) == ["buy milk"]


# A test that needs a database can follow the same pattern:
# connect_database(tmp_path / "test.db") creates a fresh database for each test.


# --- 6. A HAND-WRITTEN FAKE INSTEAD OF MagicMock ----------------------------

class FakeClient:
    """Pretend to be an AI client, return a fixed reply, and record messages."""

    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


def ask_ai(question, df, client):
    """Ask the supplied client a question about a dataframe-like value."""
    response = client.chat.completions.create(
        model="any-model",
        messages=[
            {
                "role": "user",
                "content": f"Question: {question}\nData: {df}",
            }
        ],
    )
    return response.choices[0].message.content


def test_ask_ai_uses_the_fake_without_a_key_or_internet():
    fake = FakeClient()

    answer = ask_ai("What is the total?", {"total": 12}, client=fake)

    assert answer == "fake answer"
    assert fake.sent[-1]["content"] == (
        "Question: What is the total?\nData: {'total': 12}"
    )


# --- 7. WHERE THE TESTS LIVE ------------------------------------------------

# Tests import project files, for example:
# from app_model.users import register_user
#
# Python can find app_model only when the project folder is on its path.
# Running from inside CST1510_CW2 with:
#   python -m pytest
# adds that folder to Python's path.
#
# Plain pytest may not add the project folder in the same way, so prefer:
#   python -m pytest


# --- TRY IT -----------------------------------------------------------------
# 1. Change "fake answer" in FakeClient and watch the test fail.
# 2. Write a test that saves two notes and loads them back in the same order.
# 3. Add a test that confirms ask_ai sends the question and dataframe to the
#    fake client.
