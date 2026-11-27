import re
import sqlite3
from secrets import token_urlsafe

from flask import current_app
from itsdangerous import BadSignature, URLSafeSerializer

from .db import get_db, screening_seats


class BookingError(Exception):
    def __init__(self, kind, seats=()):
        super().__init__(kind)
        self.kind = kind
        self.seats = seats


def signer():
    return URLSafeSerializer(current_app.secret_key, salt="cinebook-confirmation")


def parse_seats(values):
    if not values or any(not re.fullmatch(r"[1-9][0-9]{0,18}", value) for value in values):
        raise BookingError("selection")
    seat_ids = tuple(sorted(map(int, values)))
    if len(set(seat_ids)) != len(seat_ids) or seat_ids[-1] > 2**63 - 1:
        raise BookingError("selection")
    return seat_ids


def validate_selection(screening, seat_ids):
    if screening["start_instant"] <= current_app.config["CLOCK"]():
        raise BookingError("started")
    seats = screening_seats(screening)
    selected = set(seat_ids)
    seats = [seat for seat in seats if seat["id"] in selected]
    if not seat_ids or len(seats) != len(seat_ids):
        raise BookingError("selection")
    unavailable = [f"{seat['row_label']}{seat['seat_number']}" for seat in seats if seat["booked"]]
    if unavailable:
        raise BookingError("conflict", unavailable)
    return seats


def issue_attempt(screening, seat_ids, guest):
    seats = validate_selection(screening, seat_ids)
    token = signer().dumps({
        "id": token_urlsafe(24), "guest": guest,
        "screening": screening["id"], "seats": seat_ids,
    })
    return seats, token


def verify_attempt(token, guest):
    try:
        attempt = signer().loads(token)
    except BadSignature as error:
        raise BookingError("token") from error
    if not guest or attempt["guest"] != guest:
        raise BookingError("token")
    return attempt


def confirm_attempt(attempt):
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        previous = db.execute(
            """SELECT booking_reference FROM reservation
               WHERE confirmation_attempt_id = ? AND guest_session_id = ?""",
            (attempt["id"], attempt["guest"]),
        ).fetchone()
        if previous:
            return previous["booking_reference"]

        screening = db.execute("SELECT * FROM screening WHERE id = ?", (attempt["screening"],)).fetchone()
        if screening is None:
            raise BookingError("missing")
        seats = validate_selection(screening, attempt["seats"])
        reference = token_urlsafe(18)
        reservation = db.execute(
            """INSERT INTO reservation (screening_id, booking_reference, confirmation_attempt_id,
               guest_session_id, confirmation_instant) VALUES (?, ?, ?, ?, ?)""",
            (screening["id"], reference, attempt["id"], attempt["guest"],
             int(current_app.config["CLOCK"]())),
        ).lastrowid
        db.executemany(
            "INSERT INTO ticket (reservation_id, screening_id, seat_id, auditorium_id) VALUES (?, ?, ?, ?)",
            [(reservation, screening["id"], seat["id"], screening["auditorium_id"]) for seat in seats],
        )
        db.execute("COMMIT")
        return reference
    except sqlite3.Error as error:
        if (error.sqlite_errorcode & 0xff) in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
            raise BookingError("busy") from error
        current_app.logger.exception("Unable to record reservation")
        raise BookingError("storage") from error
    finally:
        if db.in_transaction:
            db.execute("ROLLBACK")
