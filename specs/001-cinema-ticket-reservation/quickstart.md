# Quickstart — Local Demo and Verification

Run these commands from the repository root.

## Setup

Use CPython 3.13 with the standard `sqlite3` module and system IANA time-zone data,
a browser, and a writable local project directory. Dependency installation needs
package access or a local wheel cache. The app, assets and tests run offline
after setup.

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export CINEBOOK_INSTANCE_PATH="$PWD/instance"
python -m flask --app cinebook seed-demo
python -m flask --app cinebook run --host 127.0.0.1
```

Open `http://127.0.0.1:5000/`. The seed command preserves the existing instance.
For a fresh set of upcoming screenings when fixtures expire, set
`CINEBOOK_INSTANCE_PATH` to a new directory, seed it, and run the app with that
same path. Keep the original directory to retain its reservations.

## Automated checks

Run `python -m unittest discover -s tests -v`. Use independent clients and SQLite
connections for concurrent writes, with a barrier to start both attempts and a
shared temporary database file. Every automated verification references its FR
IDs. The suite covers:

| Scenario | Expected outcome |
| --- | --- |
| Catalog, schedule, seat selection and review | Correct data, empty and sold-out states, selection changes, and matching review summary. FR-001–007 |
| Successful booking and new app instance | Reference and tickets persist, and only seats at that screening become unavailable. FR-004, FR-008 |
| Invalid selections and screening time boundary | Empty, repeated, or out-of-screening selections book zero seats and link back to seat selection for a known screening. A new attempt at or after showtime links to remaining screenings. Stale availability identifies conflicting seats and shows fresh availability. FR-009 |
| Failure after some inserts | No reservation or tickets remain after rollback. A later valid retry succeeds. FR-009 |
| 20 concurrent trials with distinct overlapping sets, such as A1/A2 and A2/A3 | Exactly one reservation and two tickets per trial. The shared seat has one owner, the losing guest sees fresh availability, and their exclusive seat stays free. FR-008, FR-009, SC-002 |
| Concurrent disjoint selections | Both can book. If an attempt encounters temporary contention, retry the unchanged confirmation and confirm it succeeds while its seats are still available and the screening is upcoming. Neither attempt gets a seat conflict from the other. FR-009 |
| Concurrent submissions of one attempt | One reservation and one set of tickets. Both successful responses identify the original reference. Retry with the same token if temporary contention delays a response. FR-008, FR-010 |
| Lost success response | Discard the successful response, restart using the same instance, advance the test clock past the screening start, and retry from the original guest session. Expect the original reference and no extra tickets. FR-008, FR-010 |
| Retry versus new attempt | A temporary failure permits retry with the original token. Changing the screening or seat set requires a new review and token. Another guest session cannot reuse the original token. FR-007, FR-009, FR-010 |

**Automated results** — 17 tests passed, including all 20
partial-overlap trials, disjoint bookings, duplicate submissions, forced
rollback, replay after restart and showtime, and same-instance reseeding.
Two recovery regressions check that rejected or expired form sessions return
403 with a recovery link and do not create a reservation, and that unavailable
and other guests' receipts return identical 404 pages without leaking the
booking reference. The original guest can still open the receipt.

With network sockets disabled, three Flask test-client scenarios also passed.
They covered reviewing and confirming a changed selection using native form
submissions, preserving the receipt and booked seats after a new app instance,
and preserving the same booking after reseeding. These were in-process checks.

## Browser demonstration

1. With external services unavailable, browse a sample movie, select a screening,
   choose two seats, review and confirm. Record the booking reference and keep
   the receipt URL. In another browser session, check the seats are booked.
   (FR-001–008, FR-012, SC-003)
2. Stop and restart the server using the same instance path. Reload the receipt
   in the original guest session and open the screening in a fresh session.
   Expect the same reference and tickets on the receipt and both seats booked
   for that screening. (FR-008)
3. Stop the server and rerun `python -m flask --app cinebook seed-demo` with the
   same `CINEBOOK_INSTANCE_PATH`. Restart the server and verify that the original
   guest can reopen the receipt with the same reference and tickets and that a
   fresh session still sees those seats as booked. (FR-008, FR-012)
4. At 360 and 1280 CSS pixels, verify the flow using only the keyboard. Check
   seat labels, seat states, a recoverable error and confirmation with a screen
   reader. (FR-011, SC-004)
5. With JavaScript enabled, select and deselect seats and check that the live
   count updates and is announced. With JavaScript disabled, choose seats and
   proceed to review. Verify the exact count, return to change the selection,
   and review again. In both modes, switching screenings clears the selection.
   (FR-005, FR-007)
6. Observe ten first-time participants using fresh demo data or independent
   available seat sets. Measure catalog-to-confirmation time and record whether
   each completed on the first attempt without help. Pass when at least nine
   participants each finish within three minutes. (SC-001)

### Loopback HTTP verification

A live loopback HTTP run confirmed the catalog-to-receipt flow and booked-seat
visibility using native form submissions.

### Independent browser observations — 2026-11-27

- The catalog displayed three movies. The Quiet Orbit displayed two screenings.
- Selecting A1, selecting A2, then deselecting A2 changed the live count from
  0 to 1 to 2 to 1.
- Reservation review and confirmation showed the correct screening, auditorium,
  and seat. Confirmation displayed the booking reference.
- A1 became unavailable for the booked screening and remained available for
  another screening.
- At 375 CSS pixels, no horizontal overflow was observed on the catalog,
  seating, or review pages. The catalog displayed correctly at 1575 CSS pixels.
- Tab, Shift+Tab, Space, and Enter worked for the tested seat selection and
  confirmation interactions.

### Pending acceptance criteria

The browser host was unavailable during the convergence implementation pass,
so that pass added automated evidence only.

- Complete the exact 360 and 1280 CSS pixel checks and the full keyboard-only
  booking flow. Verify seat labels, states, errors, and confirmation with a
  screen reader. (FR-011, SC-004)
- Complete the booking flow in a browser with JavaScript disabled, including
  the exact review count and the option to change seats. (FR-005, FR-007)
- Verify the browser demo with external services unavailable and repeat the
  restart and same-instance reseeding checks in a browser. (FR-008, FR-012, SC-003)
- Run the ten-participant first-use usability study. (SC-001)

T024 and convergence tasks T026–T028 remain unchecked.
