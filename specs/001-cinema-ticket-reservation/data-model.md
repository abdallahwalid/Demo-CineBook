# Data Model — CineBook Ticket Reservation

| Entity | Fields and relationships |
| --- | --- |
| Movie | ID, title, synopsis. Has zero or more screenings. |
| Auditorium | ID and display name. Owns seats and hosts screenings. |
| Screening | ID, movie ID, auditorium ID, start instant in UTC. Display dates and times in the cinema's configured IANA time zone. |
| Seat | ID, auditorium ID, row label and positive seat number. Row and number are unique within an auditorium. |
| Reservation | ID, screening ID, unique opaque booking reference, unique confirmation attempt ID, guest session ID, confirmation instant. Has one or more tickets. |
| Ticket | Reservation ID, screening ID, seat ID and auditorium ID. Uniqueness on (screening ID, seat ID) prevents double booking. |

## Integrity and lifecycle

- Enable foreign keys on every connection. Use composite foreign keys from tickets
  to (reservation ID, screening ID), (screening ID, auditorium ID), and
  (seat ID, auditorium ID), with the corresponding unique parent keys. This
  ensures that a ticket belongs to its reservation's screening and auditorium.
- A screening is upcoming only while its start instant is strictly later than
  the current time. Seat availability is derived from ticket existence for that
  screening. A guest's selection has no effect on availability. (FR-002, FR-004–006)
- A reviewed selection is represented by a signed token, with no pending record
  in the database. On success the state moves directly to confirmed. Reservation
  and tickets are created together and survive a restart. (FR-007, FR-008)
- Reject an empty selection, repeated seat IDs, seats outside the auditorium,
  unavailable seats and a screening at or past its start time. Use an injectable
  clock in tests. A failed write rolls back the entire reservation. (FR-009)

## Confirmation transaction

1. Validate the guest session and signed token. Open a request-local connection
   in SQLite autocommit mode with foreign keys and a bounded busy timeout enabled.
2. Execute `BEGIN IMMEDIATE`. Look up the attempt ID. If it already succeeded for
   the same guest, end the transaction and return its existing receipt. (FR-010)
3. Read the clock and recheck the screening, complete seat set and availability.
   On validation failure, roll back. Return conflicting seats and a refreshed
   view when the conflict is inventory-related.
4. Insert the reservation and all tickets, then execute SQL `COMMIT`. Report
   success only after commit. On write or commit failure, roll back any open
   transaction. Give a retry action for temporary contention and keep the same
   token for retry. (FR-008–010)

Keep the database and session signing secret in the persistent local instance
directory. Initialization may add fixture data once per database and must preserve
bookings on later invocations. Generate demo screenings relative to setup time and
document how to start a fresh demo in a separate instance when fixtures expire.
(FR-008, FR-010, FR-012)
