# Research — CineBook Ticket Reservation

## Application stack

- **Decision** — Use CPython 3.13, Flask 3.1 with Jinja templates, native HTML forms,
  responsive CSS, and a small local JavaScript enhancement for the seat count.
- **Rationale** — Templates and forms share one process and origin, and provide a
  complete booking flow even without JavaScript. Flask supplies routing, form
  handling, and a test client. Keep application assets local and lock Python
  dependencies for reproducible setup. [Flask testing documentation](https://flask.palletsprojects.com/en/stable/testing/)
- **Alternatives considered** — Django offers a larger set of features, including
  administration and accounts, which are outside this release. A separate browser
  application and API would add a build pipeline and a second interface to maintain.

## Local persistence and concurrent booking

- **Decision** — Use a file-backed SQLite database via Python's standard-library
  `sqlite3`, with short explicit write transactions and database constraints.
- **Rationale** — SQLite runs in-process and persists bookings across restarts.
  It serializes writers, which fits a single-cinema demo. `BEGIN IMMEDIATE`
  acquires the write transaction before the service checks availability. A unique
  constraint on screening and seat protects the inventory at the database level.
  Use a bounded busy timeout and report temporary contention distinctly from an
  actual seat conflict. [SQLite transactions](https://sqlite.org/lang_transaction.html)
  [Python sqlite3](https://docs.python.org/3.12/library/sqlite3.html)
- **Alternatives considered** — JSON files would require custom locking and
  atomic update logic. PostgreSQL would add a separate service to set up and
  operate. An ORM would add an abstraction over a small schema whose critical path
  depends on explicit transaction behavior.

## Confirmation retries

- **Decision** — Bind a server-issued signed review token to a guest session, a
  screening, the reviewed seat set, and a random attempt ID. Store the successful
  attempt ID with the reservation and redirect to the receipt after commit.
- **Rationale** — A retry after a lost response can find the original reservation.
  The signed selection prevents a submitted confirmation from changing the seats
  the guest reviewed. Checking for a prior success before validating availability
  preserves the receipt even after the seats become booked or the screening starts.
- **Alternatives considered** — Disabling the confirm button only addresses
  repeated clicks in the current tab. A pending-booking table introduces expiry
  and cleanup work for a flow that has no seat holds.

## Automated and manual verification

- **Decision** — Use standard-library `unittest`, Flask's test client and temporary
  on-disk SQLite databases. Use independent connections in synchronized
  concurrency tests. Verify screen reader behavior and first-use completion in a
  browser with human reviewers.
- **Rationale** — The suite exercises the same constraints and transaction
  behavior as the demo and runs locally without a browser driver. Manual checks
  validate real keyboard and screen reader behavior. [Flask test client](https://flask.palletsprojects.com/en/stable/testing/#sending-requests-with-the-test-client)
- **Alternatives considered** — An in-memory database cannot exercise restart
  persistence. Browser automation would add tooling and still leave screen reader
  and first-use acceptance checks for human review.
