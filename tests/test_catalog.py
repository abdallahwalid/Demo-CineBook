from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from support import AppTest


class CatalogTests(AppTest):
    def test_catalog_and_local_showtimes(self):
        # FR-001, FR-002
        self.assertIn(b"The Quiet Orbit", self.client.get("/").data)
        page = self.client.get("/movies/1").data
        self.assertIn(b"mysterious broadcast", page)
        time = datetime.fromtimestamp(self.now + 26 * 3600, timezone.utc)
        local = time.astimezone(ZoneInfo("Europe/Paris")).strftime("%H:%M")
        self.assertIn(local.encode(), page)
        self.assertLess(page.index(b"/screenings/1/seats"), page.index(b"/screenings/2/seats"))

    def test_empty_and_unknown(self):
        # FR-003
        self.now += 60 * 3600
        self.assertIn(b"No upcoming screenings", self.client.get("/movies/1").data)
        self.assertEqual(404, self.client.get("/movies/999").status_code)
        with self.app.app_context():
            self.query("DELETE FROM ticket")
            self.query("DELETE FROM reservation")
            self.query("DELETE FROM screening")
            self.query("DELETE FROM movie")
        self.assertIn(b"No movies", self.client.get("/").data)

    def test_showtime_is_excluded_at_cutoff(self):
        # FR-002
        self.now += 26 * 3600
        self.assertNotIn(b"/screenings/1/seats", self.client.get("/movies/1").data)
