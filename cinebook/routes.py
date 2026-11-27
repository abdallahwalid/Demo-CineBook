from datetime import datetime, timezone

from flask import Blueprint, abort, current_app, redirect, render_template, request, session, url_for

from .db import get_db, screening_seats
from .reservations import BookingError, confirm_attempt, issue_attempt, parse_seats, verify_attempt

bp = Blueprint("web", __name__)


def local_showtime(timestamp):
    local = datetime.fromtimestamp(timestamp, timezone.utc).astimezone(
        current_app.config["CINEMA_ZONE"]
    )
    return local.strftime("%a %d %b %Y · %H:%M")


@bp.get("/")
def catalog():
    movies = get_db().execute("SELECT * FROM movie ORDER BY id").fetchall()
    return render_template("catalog.html", movies=movies)


@bp.get("/movies/<int:movie_id>")
def movie_detail(movie_id):
    if movie_id > 2**63 - 1:
        abort(404)
    db = get_db()
    movie = db.execute("SELECT * FROM movie WHERE id = ?", (movie_id,)).fetchone()
    if movie is None:
        abort(404)
    screenings = db.execute(
        """SELECT screening.*, auditorium.display_name FROM screening
           JOIN auditorium ON auditorium.id = screening.auditorium_id
           WHERE movie_id = ? AND start_instant > ? ORDER BY start_instant, screening.id""",
        (movie_id, current_app.config["CLOCK"]()),
    ).fetchall()
    return render_template("movie.html", movie=movie, screenings=screenings, showtime=local_showtime)


def get_screening(screening_id):
    if screening_id > 2**63 - 1:
        return None
    return get_db().execute(
        """SELECT screening.*, auditorium.display_name, movie.title
           FROM screening JOIN auditorium ON auditorium.id = screening.auditorium_id
           JOIN movie ON movie.id = screening.movie_id WHERE screening.id = ?""",
        (screening_id,),
    ).fetchone()


def seating(screening, message=None, status=200):
    seats = screening_seats(screening)
    return render_template(
        "seats.html", screening=screening, seats=seats, message=message,
        sold_out=all(seat["booked"] for seat in seats), showtime=local_showtime,
    ), status


@bp.get("/screenings/<int:screening_id>/seats")
def choose_seats(screening_id):
    screening = get_screening(screening_id)
    if screening is None:
        abort(404)
    return seating(screening)


def booking_error(error, screening=None, token=None, screening_id=None):
    if error.kind == "missing":
        abort(404)
    if error.kind == "selection":
        return seating(screening, "Choose one or more distinct seats for this screening.", 400)
    if error.kind == "conflict":
        return seating(screening, f"These seats are now booked: {', '.join(error.seats)}. Choose available seats.", 409)
    if error.kind == "started":
        return render_template(
            "error.html", message="This screening has started. Choose another showtime.",
            back=url_for("web.movie_detail", movie_id=screening["movie_id"]), back_label="Other screenings",
        ), 409
    if error.kind in ("busy", "storage"):
        message = (
            "Booking is temporarily busy. Retry this confirmation."
            if error.kind == "busy" else "The reservation could not be saved. Retry or choose seats again."
        )
        back = url_for("web.choose_seats", screening_id=screening_id)
        return render_template(
            "error.html", message=message, back=back, back_label="Choose seats again", attempt=token,
        ), 503 if error.kind == "busy" else 500
    return render_template(
        "error.html", message="This confirmation is invalid. Start a new reservation.",
        back=url_for("web.catalog"), back_label="Movies",
    ), 400


@bp.post("/screenings/<int:screening_id>/review")
def review(screening_id):
    screening = get_screening(screening_id)
    if screening is None:
        abort(404)
    try:
        seat_ids = parse_seats(request.form.getlist("seat_id"))
        seats, token = issue_attempt(screening, seat_ids, session["guest"])
    except BookingError as error:
        return booking_error(error, screening)
    return render_template(
        "review.html", screening=screening, seats=seats, attempt=token, showtime=local_showtime,
    )


@bp.post("/reservations/confirm")
def confirm():
    token = request.form.get("attempt", "")
    try:
        attempt = verify_attempt(token, session.get("guest"))
    except BookingError as error:
        return booking_error(error)
    try:
        reference = confirm_attempt(attempt)
    except BookingError as error:
        screening_id = attempt["screening"]
        if error.kind in ("busy", "storage"):
            return booking_error(error, token=token, screening_id=screening_id)
        return booking_error(error, get_screening(screening_id))
    return redirect(url_for("web.receipt", reference=reference), code=303)


@bp.get("/reservations/<reference>")
def receipt(reference):
    db = get_db()
    reservation = db.execute(
        "SELECT * FROM reservation WHERE booking_reference = ? AND guest_session_id = ?",
        (reference, session.get("guest")),
    ).fetchone()
    if reservation is None:
        return render_template(
            "error.html",
            heading="Receipt unavailable",
            message="Open the receipt in the browser session used to book, or return to the movie catalog.",
            back=url_for("web.catalog"),
            back_label="Browse movies",
        ), 404
    seats = db.execute(
        """SELECT seat.row_label, seat.seat_number FROM ticket JOIN seat ON seat.id = ticket.seat_id
           WHERE reservation_id = ? ORDER BY seat.row_label, seat.seat_number""",
        (reservation["id"],),
    ).fetchall()
    return render_template(
        "receipt.html", screening=get_screening(reservation["screening_id"]), seats=seats,
        reference=reference, showtime=local_showtime,
    )
