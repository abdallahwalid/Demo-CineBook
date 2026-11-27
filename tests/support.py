import re
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from cinebook import create_app
from cinebook.db import get_db

NOW = 1_800_000_000


class AppTest(TestCase):
    def setUp(self):
        instance = self.enterContext(TemporaryDirectory())
        self.now = NOW
        self.config = {
            "DATABASE": Path(instance) / "app.sqlite3",
            "SECRET_PATH": Path(instance) / "key",
            "TESTING": True,
            "CLOCK": lambda: self.now,
        }
        self.app = create_app(self.config)
        result = self.app.test_cli_runner().invoke(args=["seed-demo"])
        self.assertEqual(result.exit_code, 0, result.output)
        self.client = self.app.test_client()

    def query(self, sql, values=()):
        with self.app.app_context():
            return get_db().execute(sql, values).fetchall()

    def csrf(self, client=None):
        client = self.client if client is None else client
        client.get("/screenings/1/seats")
        with client.session_transaction() as guest:
            return guest["csrf"]

    def review(self, seats=(1, 2), client=None, screening=1):
        client = self.client if client is None else client
        csrf = self.csrf(client)
        response = client.post(
            f"/screenings/{screening}/review",
            data={"seat_id": list(seats), "csrf": csrf},
        )
        self.assertEqual(response.status_code, 200, response.get_data(as_text=True))
        token = re.search(rb'name="attempt" value="([^"]+)"', response.data)
        self.assertIsNotNone(token)
        return {"csrf": csrf, "attempt": token[1].decode()}

    def confirm(self, form, client=None):
        client = self.client if client is None else client
        return client.post("/reservations/confirm", data=form)
