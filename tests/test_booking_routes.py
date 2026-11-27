from cinebook import create_app
from support import AppTest


class BookingRouteTests(AppTest):
    def test_review_and_receipt_survive_restart(self):
        # FR-005, FR-007, FR-008, FR-011
        form = self.review()
        response = self.confirm(form)
        self.assertEqual(303, response.status_code)
        cookie = self.client.get_cookie("session")
        app = create_app(self.config)
        guest = app.test_client()
        guest.set_cookie(cookie.key, cookie.value)
        receipt = guest.get(response.location)
        self.assertIn(b"2 tickets", receipt.data)
        self.assertIn(b"A1", receipt.data)
        self.assertIn(b"A2", receipt.data)
        fresh = app.test_client()
        self.assertIn(b"A1 booked", fresh.get("/screenings/1/seats").data)
        self.assertEqual(404, fresh.get(response.location).status_code)

    def test_review_details_and_changed_selection(self):
        # FR-005, FR-007, FR-010
        csrf = self.csrf()
        review = self.client.post("/screenings/1/review", data={"csrf": csrf, "seat_id": [1, 2]})
        for marker in (b"The Quiet Orbit", b"Screen 1", b"A1", b"A2", b"2 tickets", b"Change seats"):
            self.assertIn(marker, review.data)
        original = self.review()
        changed = self.review((3,))
        self.assertNotEqual(original["attempt"], changed["attempt"])
        receipt = self.confirm(changed)
        body = self.client.get(receipt.location).data
        self.assertIn(b"A3", body)
        self.assertNotIn(b"A1", body)

    def test_csrf_and_guest_binding(self):
        # FR-009, FR-010
        form = self.review()
        self.assertEqual(403, self.confirm({"attempt": form["attempt"]}).status_code)
        other = self.app.test_client()
        self.assertEqual(400, self.confirm({**form, "csrf": self.csrf(other)}, other).status_code)
        self.assertEqual(0, len(self.query("SELECT id FROM reservation WHERE guest_session_id != 'demo'")))

    def test_reseed_preserves_booking(self):
        # FR-008, FR-012
        response = self.confirm(self.review())
        self.assertEqual(303, response.status_code)
        restarted = create_app(self.config)
        result = restarted.test_cli_runner().invoke(args=["seed-demo"])
        self.assertEqual(0, result.exit_code, result.output)
        self.assertIn("Existing bookings preserved", result.output)
        guest = restarted.test_client()
        cookie = self.client.get_cookie("session")
        guest.set_cookie(cookie.key, cookie.value)
        self.assertIn(b"2 tickets", guest.get(response.location).data)
        fresh = restarted.test_client()
        self.assertIn(b"A1 booked", fresh.get("/screenings/1/seats").data)
