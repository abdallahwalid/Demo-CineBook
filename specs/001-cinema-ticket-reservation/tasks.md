---
description: "Implementation and verification tasks for CineBook ticket reservation"
---

# Tasks: CineBook Ticket Reservation

**Input** — [Spec](spec.md), [plan](plan.md), [research](research.md), [data model](data-model.md), [web contract](contracts/web.md), and [quickstart](quickstart.md).

**Tests** — Automated critical-path and edge-case coverage is required by the constitution and specified in the plan and quickstart. Use standard-library `unittest`, Flask clients, an injectable clock, and temporary on-disk SQLite databases. Write story tests against the contract before implementing the corresponding behavior.

**Format** — `[ID] [P?] [Story?] Description`. Parallel tasks use distinct files and can start together after their listed prerequisites. Paths are relative to the repository root unless linked as design references.

## Phase 1: Setup (Shared Infrastructure)

- [X] T001 [P] Pin Flask 3.1 and resolved dependencies for CPython 3.13 in `requirements.txt`. (FR-012)
- [X] T002 [P] Add local environment, cache, and default instance exclusions in `.gitignore`. (FR-008, FR-012)

## Phase 2: Foundational (Blocking Prerequisites)

- [X] T003 [P] Define the tables and database constraints in `cinebook/schema.sql`, including the composite parent and ticket foreign keys and booking uniqueness. Cite [data-model.md entity table](data-model.md#data-model--cinebook-ticket-reservation) for `Movie.id`, `Movie.title`, `Movie.synopsis`, `Auditorium.id`, `Auditorium.display_name`, `Screening.id`, `Screening.movie_id`, `Screening.auditorium_id`, `Screening.start_instant`, `Seat.id`, `Seat.auditorium_id`, `Seat.row_label`, `Seat.seat_number`, `Reservation.id`, `Reservation.screening_id`, `Reservation.booking_reference`, `Reservation.confirmation_attempt_id`, `Reservation.guest_session_id`, `Reservation.confirmation_instant`, `Ticket.reservation_id`, `Ticket.screening_id`, `Ticket.seat_id`, and `Ticket.auditorium_id`. Field identifiers use snake case for the table's prose labels. (FR-001, FR-002, FR-004, FR-008–010)
- [X] T004 [P] Implement request-local SQLite connections, teardown, per-connection foreign keys and bounded busy timeout, and repeatable schema initialization in `cinebook/db.py`. Follow [data-model.md confirmation transaction](data-model.md#confirmation-transaction). (FR-008–010, FR-012)
- [X] T005 Wire the factory, configurable instance path and cinema time zone, injectable clock, stable local signing secret, and guest session and CSRF handling in `cinebook/__init__.py` (after T003–T004). (FR-002, FR-008, FR-010, FR-012)
- [X] T006 [P] Implement the idempotent `seed-demo` command in `cinebook/demo.py` and register it in `cinebook/__init__.py` after T005. Supply local movies, future screenings, and representative available, booked, and sold-out states. Preserve bookings on repeat setup. (FR-001–004, FR-006, FR-008, FR-012)
- [X] T007 [P] Add the shared page shell and responsive, local styling in `cinebook/templates/base.html` and `cinebook/static/styles.css` after T005. Include keyboard-visible focus and accessible status and error presentation. (FR-011, FR-012)
- [X] T008 [P] Add shared test helpers for an isolated app, fixed clock, seeded catalog/seat fixtures, and independent clients in `tests/support.py` after T005. (FR-002, FR-004, FR-008–010)

## Phase 3: User Story 1 - Browse Movies and Pick a Screening (Priority: P1)

**Goal** — Let visitors browse titles and synopses and pick an upcoming showtime.

**Independent test** — Seed a catalog, open a title, and verify that only its upcoming screenings are listed in cinema-local time. Cover empty catalog and empty schedule.

### Tests for User Story 1

- [X] T009 [P] [US1] Write catalog and movie-detail contract tests in `tests/test_catalog.py` for both GET routes, including titles, synopses, empty states, 404, local times, ordering, and the showtime cutoff. (FR-001–003)

### Implementation for User Story 1

- [X] T010 [US1] Implement catalog and movie-detail routes and queries in `cinebook/routes.py` and register the routes in `cinebook/__init__.py` after T009. Use the canonical cutoff and cinema-local display for `Screening.start_instant` in [data-model.md](data-model.md#integrity-and-lifecycle). (FR-001–003)
- [X] T011 [US1] Render catalog, movie detail, empty states, and showtime choices in `cinebook/templates/catalog.html` and `cinebook/templates/movie.html`. Link showtime choices to the seat URL in the web contract. T014 implements the destination. Run `tests/test_catalog.py` at the story checkpoint. (FR-001–003, FR-011)

## Phase 4: User Story 2 - Choose Seats (Priority: P2)

**Goal** — Let visitors distinguish seat states and edit a selection for one screening.

**Independent test** — Open a fixture screening directly, select and deselect available seats, switch screenings, and open a sold-out screening. The review-page fallback is verified once US3 supplies the review route.

### Tests for User Story 2

- [X] T012 [P] [US2] Write the seating-route contract tests in `tests/test_seats.py` for seat labels, availability scoped by screening, booked-seat restrictions, a clean selection when switching screenings, sold-out recovery, and unknown screening. (FR-004–006)

### Implementation for User Story 2

- [X] T013 [P] [US2] Implement the local live count and status announcement in `cinebook/static/seats.js` against the seat template contract of native named checkboxes and a status region. Count selected checkboxes on entry and after changes. (FR-005, FR-011)
- [X] T014 [US2] Implement the seating GET route and ticket-derived availability in `cinebook/routes.py` after T010 and T012. Use [data-model.md](data-model.md#integrity-and-lifecycle) for screening-specific `Ticket.screening_id` and `Ticket.seat_id` availability. (FR-002, FR-004–006)
- [X] T015 [US2] Render seat states, native checkbox form, status region, and sold-out recovery in `cinebook/templates/seats.html` after T013–T014. Use the web contract URL `/screenings/<screening_id>/review` as the native form action until T021 registers the review endpoint, so the seating page renders independently. Run `tests/test_seats.py` at the story checkpoint. (FR-004–007, FR-011)

## Phase 5: User Story 3 - Confirm a Reservation (Priority: P3)

**Goal** — Review, confirm, and retrieve a durable reservation while preserving seat and attempt integrity.

**Independent test** — Start from an isolated screening fixture, review and confirm seats, reopen the receipt after restart in the original guest session, and verify booked seats in a fresh session. Exercise invalid input, rollback, concurrent confirmation, and replay.

### Tests for User Story 3

- [X] T016 [P] [US3] Write review, confirmation, and receipt contract tests in `tests/test_booking_routes.py`. Cover review details and exact count without JavaScript, changed selections, invalid input and recovery, guest session and CSRF restrictions, successful redirect and receipt, fresh-session availability, and receipt access after restart. (FR-005, FR-007–011)
- [X] T017 [P] [US3] Write booking integrity tests in `tests/test_reservation_integrity.py` for empty, repeated, out-of-screening and stale selections, screening start boundary, forced partial-write rollback, busy retry, and lost-success replay after restart and showtime. Assert unchanged retries keep attempt identity and another guest cannot reuse it. (FR-008–010)
- [X] T018 [P] [US3] Write synchronized booking tests in `tests/test_reservation_concurrency.py` using separate clients/connections and a shared disk database. Cover 20 partial-overlap trials, disjoint attempts, and simultaneous submissions of one attempt, asserting reservation/ticket counts, fresh conflict availability, and reference identity. (FR-008–010, SC-002)

### Implementation for User Story 3

- [X] T019 [US3] Implement reviewed-selection validation and signed attempt issuance in `cinebook/reservations.py` after T016–T018. Before issuing a token, apply the review rules in [data-model.md](data-model.md#integrity-and-lifecycle) for `Screening.start_instant`, `Seat.id`, and `Seat.auditorium_id`. Bind each attempt to the original guest, screening, and reviewed seat set. At confirmation, validate the signed token and guest identity first, then pass the verified attempt to T020 without checking current screening time or seat availability. (FR-007, FR-009, FR-010)
- [X] T020 [US3] Implement the single confirmation transaction in `cinebook/reservations.py` after T019. Follow [data-model.md](data-model.md#confirmation-transaction) for replay lookup by `Reservation.confirmation_attempt_id` and `Reservation.guest_session_id`, return of `Reservation.booking_reference`, and atomic creation of the reservation and its ticket set. After T019 validates the token and guest identity, look up prior success inside the transaction and return the existing reference if found. Check current screening time and seat availability only when recording a new booking. Distinguish rollback, contention, and seat conflict. (FR-008–010, SC-002)
- [X] T021 [US3] Implement the review and confirmation POSTs and guest receipt GET in `cinebook/routes.py` after T014 and T020. Enforce session and CSRF rules, use the contract's recovery paths, preserve the attempt on temporary failure, and redirect successful confirmation or replay to the existing receipt. (FR-005, FR-007–010)
- [X] T022 [US3] Render review, receipt, and recovery UI in `cinebook/templates/review.html`, `cinebook/templates/receipt.html`, and `cinebook/templates/seats.html` after T015 and T021. Show the exact count in review in both JavaScript modes, allow a return to edit, and display refreshed seat conflicts and accessible confirmation status. Run all US3 test modules at the story checkpoint. (FR-005, FR-007–011)

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T023 Run the full `tests/` suite, including the SC-002 concurrency trials and restart/replay cases, and record outcomes in `specs/001-cinema-ticket-reservation/quickstart.md` under Automated checks. (FR-001–010, SC-002)
- [ ] T024 Follow the Browser demonstration in `specs/001-cinema-ticket-reservation/quickstart.md`. Verify offline startup and booking after dependency installation, same-instance reseeding, restart, both JavaScript modes, both viewport widths, keyboard and screen reader behavior, and the first-use usability criterion. Record outcomes under Browser demonstration, including any scenarios that could not be exercised. (FR-005, FR-007, FR-008, FR-011, FR-012, SC-001, SC-003, SC-004)

## Dependencies & Execution Order

```text
Setup → Foundation → US1 catalog → US2 seating → US3 review and booking → Final verification
```

The phases integrate sequentially because they share `cinebook/routes.py` and the browser flow. Each story can be exercised with direct routes and fixtures. US2's JavaScript-free review check depends on US3. Story phase tests precede their corresponding implementation, and final checks follow all three stories.

### Parallel Opportunities

- **Setup and foundation** — T001 with T002, T003 with T004, then T006–T008 after T005.
- **US1** — Draft T009 alongside US2's T012 once fixtures exist. Each writes a separate contract test module.
- **US2** — T012 and T013 can proceed together. T014 waits for the seating contract tests and US1 route work.
- **US3** — T016–T018 can proceed together. Sequence T019–T022 because the booking service, routes, and templates integrate in that order.
- **Final verification** — Run automated and browser checks in separate instances. Record the outcomes in the shared quickstart sequentially.

## Implementation Strategy

Deliver US1 first as a browsable catalog and showtime milestone, then add US2's seat selection and US3's durable booking. The minimum end-to-end reservation demo includes all three stories. Use the quickstart for local acceptance and keep FR and SC IDs in verification evidence.

## Phase 7: Convergence

- [ ] T025 CRITICAL: Provide accessible recovery guidance for expired or invalid form sessions and unavailable booking receipts in `cinebook/__init__.py`, `cinebook/routes.py`, and `cinebook/templates/error.html`. Preserve HTTP 403/404 and avoid revealing whether a receipt belongs to another guest. Add regression coverage in `tests/test_booking_routes.py` per Constitution V, FR-011, and T021 (partial)
- [ ] T026 Verify the full browser flow at exactly 360 and 1280 CSS pixels and with keyboard alone. Check seat labels, states, errors, count announcements, and confirmation with a screen reader. With JavaScript disabled, verify the exact review count, editing seats, switching screenings, and confirmation. Record evidence in `specs/001-cinema-ticket-reservation/quickstart.md` per FR-005, FR-007, FR-011, SC-004, and T024 (partial)
- [ ] T027 Complete a browser booking with external services unavailable. Using the same instance, verify restart and reseeding preserve the original guest's receipt and the fresh session's booked-seat view. Record evidence in `specs/001-cinema-ticket-reservation/quickstart.md` per FR-008, FR-012, SC-003, and T024 (partial)
- [ ] T028 Run the first-use study with ten participants and record unaided first-attempt outcomes and completion times in `specs/001-cinema-ticket-reservation/quickstart.md`. Compare the results with the nine-of-ten, three-minute threshold per SC-001 and T024 (missing)
