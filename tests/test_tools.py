# tests/test_tools.py
# Author: Jackson Scott

import database
from tools import SpokewellTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SpokewellTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_ticket_id_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_repair", {"ticket_id": "R200"}, customer("Is repair R200 ready?")
    )

    assert "Repair R200" in reply
    assert "in repair" in reply


def test_part_lookup_finds_part_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "check_part", {"name": "brake pads"}, customer("Are brake pads available?")
    )

    assert "0" in reply
    assert "brake pads" in reply


def test_pickup_change_request_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "request_pickup_change",
        {"ticket_id": "R200", "new_date": "2026-12-01"},
        customer("Can I pick up R200 on 2026-12-01 instead?"),
    )

    assert "Request 1" in reply
    assert "sent to staff" in reply
    assert "has not changed yet" in reply
    assert database.find_repair(tools.db_file, "R200")["pickup_date"] == "2026-11-20"


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run("delete_repair", {}, customer("Please delete R200."))

    assert "There is no tool named" in reply


def test_missing_ticket_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_repair", {"ticket_id": ""}, customer("Is my bike ready?")
    )

    assert "ticket ID is missing" in reply


def test_made_up_ticket_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_repair", {"ticket_id": "R201"}, customer("Where is repair R200?")
    )

    assert "has not given that ticket ID" in reply
