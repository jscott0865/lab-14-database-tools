# tests/test_agent.py
# Author: Jackson Scott

import database
from agent import SupportChatbot
from fake_model import FakeModel
from tools import SpokewellTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Spokewell", "Be friendly.", SpokewellTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_repair", {"ticket_id": "R200"}),
            {"text": "Your repair is being worked on."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Has my repair R200 been completed?")
    assert "Repair R200" in bot.history[1]["content"]
    assert "in repair" in bot.history[1]["content"]


def test_made_up_pickup_date_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_pickup_change",
                {"ticket_id": "R200", "new_date": "2026-12-01"},
            ),
            {"text": "What date would you like to request?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change the pickup date for repair R200")
    assert database.waiting_requests(bot.tools.db_file) == []
