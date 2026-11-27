from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from support import AppTest


class ConcurrencyTests(AppTest):
    def race(self, first, second):
        barrier = Barrier(2, timeout=5)

        def submit(pair):
            client, form = pair
            barrier.wait()
            return self.confirm(form, client)

        with ThreadPoolExecutor(max_workers=2) as pool:
            return list(pool.map(submit, (first, second)))

    def test_twenty_partial_overlaps(self):
        # FR-008, FR-009, SC-002
        for trial in range(20):
            with self.subTest(trial=trial):
                first, second = self.app.test_client(), self.app.test_client()
                results = self.race((first, self.review((1, 2), first)), (second, self.review((2, 3), second)))
                self.assertEqual([303, 409], sorted(result.status_code for result in results))
                rejected = results[0] if results[0].status_code == 409 else results[1]
                self.assertIn(b"A2", rejected.data)
                self.assertIn(b"booked", rejected.data)
                expected = [1, 2] if results[0].status_code == 303 else [2, 3]
                tickets = self.query("SELECT seat_id FROM ticket WHERE screening_id=1 AND seat_id <= 3 ORDER BY seat_id")
                self.assertEqual(expected, [row["seat_id"] for row in tickets])
                self.assertEqual(1, len(self.query("SELECT id FROM reservation WHERE guest_session_id != 'demo'")))
                self.query("DELETE FROM ticket WHERE screening_id=1 AND seat_id <= 3")
                self.query("DELETE FROM reservation WHERE guest_session_id != 'demo'")

    def test_disjoint_and_same_attempt(self):
        # FR-008, FR-009, FR-010
        first, second = self.app.test_client(), self.app.test_client()
        results = self.race((first, self.review((1,), first)), (second, self.review((2,), second)))
        self.assertEqual([303, 303], [result.status_code for result in results])
        form = self.review((3, 4), first)
        cookie = first.get_cookie("session")
        second.set_cookie(cookie.key, cookie.value)
        replay = self.race((first, form), (second, form))
        self.assertEqual([303, 303], [result.status_code for result in replay])
        self.assertEqual(replay[0].location, replay[1].location)
        self.assertEqual(3, len(self.query("SELECT id FROM reservation WHERE guest_session_id != 'demo'")))
        self.assertEqual(4, len(self.query("SELECT seat_id FROM ticket WHERE screening_id=1 AND seat_id <= 4")))
