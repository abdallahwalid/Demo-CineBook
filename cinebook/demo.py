from secrets import token_urlsafe

import click
from flask import current_app
from flask.cli import with_appcontext

from .db import get_db, init_db

MOVIES = (
    ("The Quiet Orbit", "A radio operator follows a mysterious broadcast beyond the Moon."),
    ("After the Rain", "Two strangers cross paths on the last train out of a flooded city."),
    ("Midnight Matinee", "A cinema projectionist discovers a film that remembers its audience."),
)


@click.command("seed-demo")
@with_appcontext
def seed_demo():
    init_db()
    db = get_db()
    db.execute("BEGIN IMMEDIATE")
    try:
        if db.execute("SELECT id FROM demo_seed").fetchone():
            db.execute("ROLLBACK")
            click.echo("Demo already initialized. Existing bookings preserved.")
            return
        now = int(current_app.config["CLOCK"]())
        db.executemany("INSERT INTO movie VALUES (?, ?, ?)", [
            (index, *movie) for index, movie in enumerate(MOVIES, 1)
        ])
        db.execute("INSERT INTO auditorium VALUES (1, 'Screen 1')")
        db.executemany("INSERT INTO seat VALUES (?, 1, ?, ?)", [
            (row * 8 + number, label, number)
            for row, label in enumerate("ABCD") for number in range(1, 9)
        ])
        db.executemany("INSERT INTO screening VALUES (?, ?, 1, ?)", [
            (index, movie_id, now + hours * 3600)
            for index, (movie_id, hours) in enumerate(((1, 26), (1, 50), (2, 30), (3, 28)), 1)
        ])
        for screening, seats in ((1, (12, 13, 20)), (3, range(1, 33))):
            reservation = db.execute(
                "INSERT INTO reservation VALUES (NULL, ?, ?, ?, 'demo', ?)",
                (screening, token_urlsafe(18), token_urlsafe(18), now),
            ).lastrowid
            db.executemany("INSERT INTO ticket VALUES (?, ?, ?, 1)", [
                (reservation, screening, seat) for seat in seats
            ])
        db.execute("INSERT INTO demo_seed VALUES (1)")
        db.execute("COMMIT")
    finally:
        if db.in_transaction:
            db.execute("ROLLBACK")
    click.echo("CineBook demo initialized.")
