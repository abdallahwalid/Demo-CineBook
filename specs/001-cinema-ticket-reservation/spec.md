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
2. **Given** JavaScript is enabled, **when** a visitor selects or deselects a seat, **then** the count updates and is announced to assistive technology. Switching screenings clears the selection and resets the count. (FR-005)
3. **Given** JavaScript is unavailable, **when** a visitor selects seats and proceeds to review, **then** the review shows the exact seat count and offers a way to change the selection before confirmation. Switching screenings clears the previous selection. (FR-005, FR-007)
4. **Given** a sold-out screening, **when** a visitor views it, **then** CineBook identifies it as sold out and lets the visitor return to the screening list. (FR-006)

### User Story 3 - Confirm a Reservation (Priority: P3)

As a cinema visitor, I want to review my selection, reserve it, and receive a booking reference so I know which tickets I booked.

**Why this priority** — Confirmation secures the seats and gives the visitor a record of the reservation.

**Independent Test** — Start with a sample screening and selected seats, confirm the reservation, then reopen the seating view in a separate session to check availability.

**Acceptance Scenarios**

1. **Given** one or more seats are selected, **when** a visitor reviews the reservation, **then** the summary shows the movie, screening date and time, auditorium, seats, and ticket count before the visitor confirms. (FR-007)
2. **Given** all selected seats are still available and the screening is upcoming, **when** the visitor confirms, **then** CineBook records one reservation with a ticket for each seat, displays a unique booking reference and the confirmed details, and shows those seats as booked in another session. (FR-008)
3. **Given** two visitors select overlapping seats for the same screening, **when** both confirm, **then** only one reservation can claim the shared seat. The other visitor sees which seats became unavailable and can choose again from the updated seating view. The rejected attempt books zero seats, and its non-overlapping seats remain available. (FR-009)
4. **Given** a visitor has already submitted a confirmation, **when** the same confirmation is submitted again, **then** CineBook creates no additional reservation or tickets. A previously successful confirmation returns the same booking reference. (FR-010)
5. **Given** a confirmed reservation, **when** CineBook is stopped and restarted using the same instance, **then** the original guest session can reopen the receipt with the same reference and tickets, and a fresh session sees those seats as booked for that screening. (FR-008)
6. **Given** two distinct, valid attempts for disjoint seats at the same screening, **when** they arrive together, **then** both can succeed. If either encounters temporary contention, it receives a retry action for the same attempt and no seat-conflict message solely because of the other submission. (FR-009)
7. **Given** two simultaneous submissions of the same reviewed attempt, **when** they are processed, **then** they produce one reservation and one set of tickets, and both successful responses identify the same booking reference. A submission delayed by temporary contention can retry the same attempt. (FR-008, FR-010)
8. **Given** a reservation was saved but its response was lost, **when** the original guest retries the same attempt after restart and after the screening starts, **then** CineBook returns the original reference and creates no new reservation or tickets. (FR-008, FR-010)
9. **Given** a temporary failure before a reservation is saved, **when** the guest retries without changes, **then** the original attempt is reused. If the guest changes the screening or seat set, a new review and attempt are required. A different guest cannot reuse the original attempt. (FR-007, FR-009, FR-010)

### Edge Cases

- For an empty selection, repeated seat, or seat outside a known screening, the guest is directed back to that screening's seat selection to correct the input. A new confirmation at or after the screening start is rejected with a link to the movie's remaining screenings. Each rejected attempt books zero seats. (FR-009)
- If recording fails partway, no reservation or tickets from the failed attempt remain and seat availability is unchanged. A temporary failure lets the guest retry the unchanged attempt. (FR-009, FR-010)
- A seat booked for one screening remains independently available for another screening in the same auditorium. (FR-004, FR-008)
- The full flow works at mobile and desktop widths and with keyboard-only operation. Assistive technology can identify seat labels, seat states, errors, and booking confirmation. (FR-011)
- With external services unavailable, a reviewer can use the documented local setup and sample data to browse a movie, select a screening and seats, and obtain a booking reference. (FR-012)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** — CineBook MUST provide a browsable movie catalog with a title and synopsis for each movie.
- **FR-002** — CineBook MUST show each selected movie's upcoming screenings with date, local start time, and auditorium, and allow a visitor to select one.
- **FR-003** — CineBook MUST explain when the catalog is empty or the selected movie has no upcoming screenings, and provide a way back to the catalog from the movie view.
- **FR-004** — CineBook MUST show seats by row and number for the selected screening, distinguish available, selected, and booked states without relying on color alone, and allow only available seats to be added.
- **FR-005** — CineBook MUST let visitors select and deselect seats and clear the selection when the screening changes. With JavaScript enabled, the selection count MUST update as seats change and be announced to assistive technology. Without JavaScript, the review page MUST show the exact count and offer a way to change the selection before confirmation.
- **FR-006** — CineBook MUST identify a sold-out screening and provide a way back to the movie's screening list.
- **FR-007** — CineBook MUST let a visitor with at least one selected seat review the movie, screening date and time, auditorium, selected seats, and ticket count before confirming.
- **FR-008** — Successful confirmation MUST record a single reservation with one ticket per selected seat, show a unique booking reference and confirmed details, and make the booked seats unavailable for that screening across sessions. The reservation, its reference and tickets, and its booked seat status MUST survive stopping and restarting the local application.
- **FR-009** — Before recording a new reservation, CineBook MUST verify that the screening start is still in the future and that the selection contains one or more distinct seats that belong to and remain available for the screening. It MUST prevent duplicate bookings under concurrent attempts and allow otherwise valid disjoint attempts to succeed. If validation or recording fails, the attempt MUST leave no reservation or tickets and make no change to seat availability. For invalid seat input at a known screening, CineBook MUST offer a return to its seat selection. For a started screening, it MUST offer a return to the movie's remaining screenings. For a seat conflict, it MUST identify the unavailable seats and show updated availability. For temporary contention, it MUST offer to retry the same confirmation.
- **FR-010** — A confirmation attempt belongs to one guest session, one screening, and one reviewed set of seats. An unchanged retry MUST reuse the original attempt. Changing seats or screening MUST require a new review and a new attempt. A different guest session MUST be prevented from reusing the attempt. Repeated or simultaneous submissions of the same attempt MUST create at most one reservation and one set of tickets. Once an attempt succeeds, retries by the original guest MUST return the original reference even if the response was lost, the app restarted, or the screening started.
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
