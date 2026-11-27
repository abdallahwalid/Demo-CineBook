import sqlite3
from contextlib import closing

from cinebook import create_app
from support import AppTest


class IntegrityTests(AppTest):
    def test_invalid_selection_and_cutoff(self):
        # FR-009
        csrf = self.csrf()
        for seats in ([], [1, 1], [33], ["invalid"]):
            with self.subTest(seats=seats):
                result = self.client.post("/screenings/1/review", data={"csrf": csrf, "seat_id": seats})
                self.assertEqual(400, result.status_code)
                self.assertIn(b"/screenings/1/review", result.data)
        form = self.review()
        self.now += 26 * 3600
        result = self.confirm(form)
        self.assertEqual(409, result.status_code)
        self.assertIn(b"/movies/1", result.data)
        self.assertFalse(self.query("SELECT id FROM reservation WHERE guest_session_id != 'demo'"))

    def test_partial_failure_rolls_back(self):
        # FR-009, FR-010
        form = self.review()
        self.query("""CREATE TRIGGER fail_second BEFORE INSERT ON ticket
                     WHEN NEW.seat_id = 2 BEGIN SELECT RAISE(ABORT, 'forced'); END""")
        with self.assertLogs(self.app.logger, level="ERROR"):
            self.assertEqual(500, self.confirm(form).status_code)
        self.assertFalse(self.query("SELECT seat_id FROM ticket WHERE screening_id=1 AND seat_id IN (1,2)"))
        self.assertFalse(self.query("SELECT id FROM reservation WHERE guest_session_id != 'demo'"))
        self.query("DROP TRIGGER fail_second")
        self.assertEqual(303, self.confirm(form).status_code)

    def test_busy_reuses_attempt(self):
        # FR-009, FR-010
        form = self.review()
        self.app.config["DB_TIMEOUT"] = 0.01
        with closing(sqlite3.connect(self.config["DATABASE"], autocommit=True)) as locker:
            locker.execute("BEGIN EXCLUSIVE")
            result = self.confirm(form)
            self.assertEqual(503, result.status_code)
            self.assertIn(form["attempt"].encode(), result.data)
            locker.execute("ROLLBACK")
        self.assertEqual(303, self.confirm(form).status_code)

    def test_lost_response_replay_after_restart_and_start(self):
        # FR-008, FR-010
        form = self.review()
        original = self.confirm(form)
        self.assertEqual(303, original.status_code)
        cookie = self.client.get_cookie("session")
        self.now += 27 * 3600
        guest = create_app(self.config).test_client()
        guest.set_cookie(cookie.key, cookie.value)
        replay = self.confirm(form, guest)
        self.assertEqual(303, replay.status_code)
        self.assertEqual(original.location, replay.location)
        self.assertEqual(1, len(self.query("SELECT id FROM reservation WHERE guest_session_id != 'demo'")))
        self.assertEqual(2, len(self.query("SELECT seat_id FROM ticket WHERE screening_id=1 AND seat_id IN (1,2)")))
