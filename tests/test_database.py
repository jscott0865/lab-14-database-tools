# tests/test_database.py
# Author: Jackson Scott

import database


def make_db(tmp_path):
    """Create a fresh database for each test."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    before = database.all_repairs(db_file)

    database.create_tables(db_file)

    after = database.all_repairs(db_file)
    assert after == before


def test_find_repair_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)

    assert database.find_repair(db_file, "R200") is not None
    assert database.find_repair(db_file, "R20") is None


def test_sql_in_a_repair_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)

    result = database.find_repair(db_file, "R200' OR '1'='1")

    assert result is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)

    number = database.add_change_request(db_file, "R200", "2026-12-01")

    assert number == 1

    request = database.find_request(db_file, number)
    assert request["ticket_id"] == "R200"
    assert request["new_date"] == "2026-12-01"
    assert request["status"] == "waiting"
    assert len(database.waiting_requests(db_file)) == 1


def test_approve_changes_the_pickup_date_once(tmp_path):
    db_file = make_db(tmp_path)

    database.add_change_request(db_file, "R200", "2026-12-01")

    assert database.approve_request(db_file, 1) == 1
    assert database.find_repair(db_file, "R200")["pickup_date"] == "2026-12-01"

    assert database.approve_request(db_file, 1) is None
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)

    original_date = database.find_repair(db_file, "R200")["pickup_date"]

    database.add_change_request(db_file, "R200", "2026-12-01")

    assert database.reject_request(db_file, 1) == 1

    assert database.find_repair(db_file, "R200")["pickup_date"] == original_date
    assert database.find_request(db_file, 1)["status"] == "rejected"
    assert database.approve_request(db_file, 1) is None
    assert database.waiting_requests(db_file) == []
