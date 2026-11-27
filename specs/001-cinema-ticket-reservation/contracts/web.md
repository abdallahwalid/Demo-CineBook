# Web Interface Contract

All pages serve local HTML. Guest identity is a random session identifier held
in a signed, HTTP-only, SameSite session cookie. Mutation requests require a
session-bound CSRF token. The booking reference is opaque and receipt access
requires the guest session that created it.

| Method and path | Success behavior | Traceability |
| --- | --- | --- |
| `GET /` | 200 with movie catalog or empty message. | FR-001, FR-003 |
| `GET /movies/<movie_id>` | 200 with title, synopsis and upcoming screenings sorted by start time. Each screening shows the local date, start time and auditorium. An empty schedule provides a route back to the catalog. | FR-001–003 |
| `GET /screenings/<screening_id>/seats` | 200 with the current seat grid, seat labels and states. Sold-out views link to the screening list. Changing screening starts with no selection. | FR-004–006 |
| `POST /screenings/<screening_id>/review` | Takes repeated `seat_id` form fields and the CSRF token. Returns 200 with the movie, time, auditorium, seats, count and signed confirmation token. Offers a way to return and change seats. A changed screening or seat set requires a new review and confirmation token. | FR-005, FR-007 |
| `POST /reservations/confirm` | Takes the signed confirmation token and CSRF token. Returns 303 to the receipt after a successful commit or on replay of a previously successful attempt. | FR-008–010 |
| `GET /reservations/<reference>` | 200 for the booking guest, with the reference, movie, screening, auditorium, tickets and count. Refreshing the receipt is read-only. | FR-008, FR-010 |

## Recoverable errors

- Return 404 for unknown movie, screening or receipt, including receipts owned by
  a different session. Return 403 for a missing or invalid CSRF token.
- Return 400 for malformed form data or a bad confirmation token. For an empty
  selection, repeated seat, or out-of-screening seat at a known screening,
  return 400 with a link back to that screening's seat selection.
- Return 409 for a screening that has started or a seat that became unavailable.
  A seat conflict identifies the affected seats and renders fresh availability.
  A started screening links back to the movie's remaining screenings.
- Return 503 with a retry action for transient storage contention. Use the same
  token so a retry can recover a prior success. Unexpected write failures show
  a generic recovery message and roll back any open transaction. (FR-009, FR-010)

## Interaction and accessibility

Use labeled native checkboxes for selectable seats. Make booked seats visible
with text or an accessible state, and communicate selection without relying on
color. Keep a visible focus indicator and a logical keyboard order. A local
script updates the count as selections change and announce it through a
status region. Without JavaScript, the review page shows the exact
selection and count and allows correction. On validation failure, show a
descriptive error summary and a clear next action. Verify the flow at 360 and
1280 CSS pixels. (FR-004–007, FR-011, SC-004)

The `seed-demo` command, database, templates and assets are local to the project.
The [quickstart](../quickstart.md) describes how to run with external services
unavailable. (FR-012, SC-003)
