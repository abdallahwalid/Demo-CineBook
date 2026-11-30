import os
from pathlib import Path
from secrets import compare_digest, token_hex
from tempfile import NamedTemporaryFile
from time import time
from zoneinfo import ZoneInfo

from flask import Flask, render_template, request, session, url_for

from .db import close_db


def create_app(config=None):
    instance = Path(os.environ.get("CINEBOOK_INSTANCE_PATH", Path.cwd() / "instance")).resolve()
    app = Flask(__name__, instance_path=str(instance))
    app.config.from_mapping(
        DATABASE=instance / "cinebook.sqlite3",
        SECRET_PATH=instance / "session.key",
        CLOCK=time,
        CINEMA_ZONE=ZoneInfo("Europe/Paris"),
        DB_TIMEOUT=2,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if config:
        app.config.update(config)
    if not app.secret_key:
        path = Path(app.config["SECRET_PATH"])
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            with NamedTemporaryFile(mode="w", dir=path.parent) as key:
                key.write(token_hex(32))
                key.flush()
                try:
                    os.link(key.name, path)
                except FileExistsError:
                    pass
        app.secret_key = path.read_text().strip()
        if not app.secret_key:
            raise RuntimeError("The CineBook session key is empty.")
    app.teardown_appcontext(close_db)

    @app.before_request
    def verify_form():
        if request.method == "POST":
            expected = session.get("csrf")
            provided = request.form.get("csrf", "")
            if not expected or not provided.isascii() or not compare_digest(expected, provided):
                return render_template(
                    "error.html",
                    heading="Booking form unavailable",
                    message="This booking form could not be verified. Return to the movie catalog and start a new booking.",
                    back=url_for("web.catalog"),
                    back_label="Browse movies",
                ), 403

    @app.context_processor
    def forms():
        return {"csrf_token": csrf_token}

    @app.errorhandler(404)
    @app.errorhandler(405)
    @app.errorhandler(500)
    def render_http_error(error):
        response = error.get_response()
        response.set_data(render_template(
            "error.html",
            heading=error.name,
            message="Return to the movie catalog to find a film or start a new booking.",
            back=url_for("web.catalog"),
            back_label="Browse movies",
        ))
        return response

    from .demo import seed_demo

    from .routes import bp

    app.register_blueprint(bp)
    app.cli.add_command(seed_demo)
    return app


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = token_hex(24)
    if "guest" not in session:
        session["guest"] = token_hex(24)
    return session["csrf"]
