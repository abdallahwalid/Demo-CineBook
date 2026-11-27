# Feature Specification: CineBook Ticket Reservation

**Feature Branch**: Current branch (`main`)

**Created**: 2026-11-27

**Status**: Draft

**Input**: Create a cinema ticket reservation web application called CineBook where users can browse movies, select screenings, choose seats and book tickets.

## Clarifications

### Session 2026-11-27

- Q: Should confirmed reservations and booked seats survive a restart of the local CineBook app? → A: Yes. Confirmed reservations and booked seats survive a restart.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Browse Movies and Pick a Screening (Priority: P1)

As a cinema visitor, I want to browse movies and choose a screening so I can decide what to watch and when.

**Why this priority** — Visitors need a title and showtime before they can choose seats.

**Independent Test** — Open a sample catalog, choose a movie, and verify that the selected showtime belongs to that movie.

**Acceptance Scenarios**

1. **Given** a catalog containing multiple movies, **when** a visitor opens the catalog, **then** each movie is listed by title and can be opened to read its synopsis. (FR-001)
2. **Given** a movie with upcoming screenings, **when** a visitor opens it, **then** CineBook shows the date, local start time, and auditorium of each upcoming screening for that movie and lets the visitor choose one. (FR-002)
3. **Given** an empty catalog or a movie with no upcoming screenings, **when** the visitor opens the relevant view, **then** CineBook explains what is unavailable. From the movie view, the visitor can return to the catalog. (FR-003)

### User Story 2 - Choose Seats (Priority: P2)

As a cinema visitor, I want to see which seats are available and pick my seats for the chosen screening.

**Why this priority** — Visitors need to know exactly where they will sit before they confirm.

**Independent Test** — Open a sample screening with both available and booked seats, then select and deselect seats.

**Acceptance Scenarios**

1. **Given** a selected screening, **when** a visitor opens its seating view, **then** each seat has a row and number, and the visitor can distinguish available, selected, and booked seats. Only available seats can be added to the selection. (FR-004)
2. **Given** a visitor has selected one or more seats, **when** they deselect a seat or switch screenings, **then** the selected seats and count update, and switching screenings clears the previous selection. (FR-005)
3. **Given** a sold-out screening, **when** a visitor views it, **then** CineBook identifies it as sold out and lets the visitor return to the screening list. (FR-006)

### User Story 3 - Confirm a Reservation (Priority: P3)

As a cinema visitor, I want to review my selection, reserve it, and receive a booking reference so I know which tickets I booked.

**Why this priority** — Confirmation secures the seats and gives the visitor a record of the reservation.

**Independent Test** — Start with a sample screening and selected seats, confirm the reservation, then reopen the seating view in a separate session to check availability.

**Acceptance Scenarios**

1. **Given** one or more seats are selected, **when** a visitor reviews the reservation, **then** the summary shows the movie, screening date and time, auditorium, seats, and ticket count before the visitor confirms. (FR-007)
2. **Given** all selected seats are still available and the screening is upcoming, **when** the visitor confirms, **then** CineBook records one reservation with a ticket for each seat, displays a unique booking reference and the confirmed details, and shows those seats as booked in another session. (FR-008)
3. **Given** two visitors select overlapping seats for the same screening, **when** both confirm, **then** only one reservation can claim the shared seat. The other visitor sees which seats became unavailable and can choose again from the updated seating view. The rejected attempt books zero seats. (FR-009)
4. **Given** a visitor has already submitted a confirmation, **when** the same confirmation is submitted again, **then** CineBook creates no additional reservation or tickets. A previously successful confirmation returns the same booking reference. (FR-010)
5. **Given** a confirmed reservation, **when** CineBook is stopped and restarted and the screening is reopened in a new session, **then** the reservation retains its original reference and tickets, and its seats still appear as booked for that screening. (FR-008)

### Edge Cases

- An empty selection, a seat outside the selected screening, or a screening that has already started is rejected at confirmation with an explanation of how to proceed. Each rejected attempt books zero seats. (FR-009)
- If a confirmation fails before the reservation is recorded, none of its seats become booked and the visitor can retry. (FR-009)
- A seat booked for one screening remains independently available for another screening in the same auditorium. (FR-004, FR-008)
- The full flow works at mobile and desktop widths and with keyboard-only operation. Assistive technology can identify seat labels, seat states, errors, and booking confirmation. (FR-011)
- With external services unavailable, a reviewer can use the documented local setup and sample data to browse a movie, select a screening and seats, and obtain a booking reference. (FR-012)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** — CineBook MUST provide a browsable movie catalog with a title and synopsis for each movie.
- **FR-002** — CineBook MUST show each selected movie's upcoming screenings with date, local start time, and auditorium, and allow a visitor to select one.
- **FR-003** — CineBook MUST explain when the catalog is empty or the selected movie has no upcoming screenings, and provide a way back to the catalog from the movie view.
- **FR-004** — CineBook MUST show seats by row and number for the selected screening, distinguish available, selected, and booked states without relying on color alone, and allow only available seats to be added.
- **FR-005** — CineBook MUST let visitors select and deselect one or more seats, show the current count, and clear the selection when the screening changes.
- **FR-006** — CineBook MUST identify a sold-out screening and provide a way back to the movie's screening list.
- **FR-007** — CineBook MUST let a visitor with at least one selected seat review the movie, screening date and time, auditorium, selected seats, and ticket count before confirming.
- **FR-008** — Successful confirmation MUST record a single reservation with one ticket per selected seat, show a unique booking reference and confirmed details, and make the booked seats unavailable for that screening across sessions. The reservation, its reference and tickets, and its booked seat status MUST survive stopping and restarting the local application.
- **FR-009** — At confirmation, CineBook MUST verify that the screening is still upcoming, the selection is nonempty, and all selected seats belong to and remain available for the screening. It MUST prevent duplicate bookings under concurrent attempts. If validation or recording fails, the attempt MUST book zero seats and show a recovery action. For a seat conflict, CineBook MUST identify the unavailable seats and show updated availability.
- **FR-010** — Resubmitting the same confirmation MUST create no additional reservation or tickets. For an already successful confirmation, CineBook MUST return its existing booking reference.
- **FR-011** — The booking flow MUST support mobile and desktop layouts, keyboard navigation with visible focus, and assistive-technology access to seat labels, seat states, errors, and confirmation status.
- **FR-012** — CineBook MUST provide sample movies, upcoming screenings, and seat availability for the full local demo, with documented steps to start it and verify the flow with external services unavailable.

### Key Entities *(include if feature involves data)*

- **Movie** — A catalog title with a synopsis and zero or more screenings.
- **Screening** — A showing of one movie at a scheduled time in a specific auditorium.
- **Seat** — A numbered place in an auditorium row. Booking availability is specific to a screening.
- **Reservation** — A confirmed booking for one screening, identified by a unique reference and containing one or more tickets.
- **Ticket** — A confirmed claim to one seat at the reservation's screening.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001** — At least 9 of 10 first-time participants complete a reservation from the catalog without assistance on their first attempt, within three minutes each. (FR-001, FR-002, FR-004, FR-005, FR-007, FR-008)
- **SC-002** — In 20 trials with two valid, simultaneous confirmation attempts for overlapping seats, each trial ends with exactly one successful reservation, zero duplicate seat bookings, and zero tickets from the rejected attempt. (FR-008, FR-009)
- **SC-003** — A reviewer follows the local demo instructions and obtains a booking reference with external services unavailable. (FR-012)
- **SC-004** — A reviewer completes the full flow at 360 and 1280 CSS pixels, completes it with a keyboard alone, and can identify seat labels, seat states, errors, and confirmation with a screen reader. (FR-004, FR-011)

## Assumptions

- The initial release supports guest reservations for one cinema with locally supplied movie, screening, and seating data. Screening times are displayed in the cinema's local time.
- A confirmed reservation is the end of the initial flow and is acknowledged on screen. Accounts, payments, email delivery, cancellations, and catalog administration are outside this release.
- Seat selection does not hold inventory. Seats are secured when the reservation succeeds.
