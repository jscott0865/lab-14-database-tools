# database.py
# Author: Jackson Scott

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the last inserted ID."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and sample rows from schema.sql."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_repair(db_file, ticket_id):
    """Find one repair by ticket ID."""
    return query_one(db_file, "SELECT * FROM repairs WHERE ticket_id = ?", (ticket_id,))


def find_part(db_file, name):
    """Find one part by name."""
    return query_one(db_file, "SELECT * FROM parts WHERE name = ?", (name,))


def part_names(db_file):
    """Return all part names."""
    rows = query_all(db_file, "SELECT name FROM parts")
    return [row["name"] for row in rows]


def add_change_request(db_file, ticket_id, new_date):
    """Create a request to change a repair's pickup date."""
    return change(
        db_file,
        "INSERT INTO change_requests (ticket_id, new_date) VALUES (?, ?)",
        (ticket_id, new_date),
    )


def find_request(db_file, number):
    """Find one change request by its number."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Return all requests waiting for staff."""
    return query_all(db_file, "SELECT * FROM change_requests WHERE status = 'waiting'")


def approve_request(db_file, number):
    """Apply the requested pickup date and approve the request."""
    request = find_request(db_file, number)

    if request is None or request["status"] != "waiting":
        return None

    change(
        db_file,
        "UPDATE repairs SET pickup_date = ? WHERE ticket_id = ?",
        (request["new_date"], request["ticket_id"]),
    )

    change(
        db_file,
        "UPDATE change_requests SET status = 'approved' WHERE number = ?",
        (number,),
    )

    return number


def reject_request(db_file, number):
    """Reject a waiting change request."""
    request = find_request(db_file, number)

    if request is None or request["status"] != "waiting":
        return None

    change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ?",
        (number,),
    )

    return number


def all_repairs(db_file):
    """Return all repair records."""
    return query_all(db_file, "SELECT * FROM repairs")
