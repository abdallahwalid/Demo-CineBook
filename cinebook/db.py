import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            autocommit=True,
            timeout=current_app.config["DB_TIMEOUT"],
        )
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    get_db().executescript(Path(__file__).with_name("schema.sql").read_text())


def screening_seats(screening):
    return get_db().execute(
        """SELECT seat.*, ticket.seat_id IS NOT NULL AS booked
           FROM seat LEFT JOIN ticket ON ticket.seat_id = seat.id AND ticket.screening_id = ?
           WHERE seat.auditorium_id = ? ORDER BY seat.row_label, seat.seat_number""",
        (screening["id"], screening["auditorium_id"]),
    ).fetchall()
