from support import AppTest


class SeatTests(AppTest):
    def test_seat_states_are_screening_specific(self):
        # FR-004, FR-005
        first = self.client.get("/screenings/1/seats").data
        second = self.client.get("/screenings/2/seats").data
        self.assertIn(b"B4 booked", first)
        self.assertIn(b'aria-label="B4"', second)
        self.assertIn(b'name="seat_id" value="12"', second)
        self.assertNotIn(b'name="seat_id" value="12"', first)
        self.assertNotIn(b" checked", second)
        self.assertIn(b'/screenings/2/review', second)

    def test_sold_out_and_unknown(self):
        # FR-006
        page = self.client.get("/screenings/3/seats").data
        self.assertIn(b"Sold out", page)
        self.assertIn(b'/movies/2', page)
        self.assertEqual(404, self.client.get("/screenings/999/seats").status_code)
