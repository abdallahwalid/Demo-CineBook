# Reservation Integrity Checklist: CineBook Ticket Reservation

**Purpose** — Review the reservation requirements for clarity, completeness, consistency, and measurable acceptance.

**Created** — 2026-11-27

**Feature** — [CineBook specification](../spec.md)

**Review ownership** — The reviewer marks an item `[x]` when the written requirements satisfy it.

## Requirement Completeness — Reservation Integrity

- [x] CHK001 Are the conditions for a valid confirmation explicit, including a nonempty set of distinct seats from the selected screening that are still available? [Completeness, Spec §FR-009]
- [x] CHK002 Is the booking cutoff defined precisely for attempts at the screening start time? [Clarity, Spec §FR-002, §FR-009]
- [x] CHK003 Does the specification define a successful booking as one reservation with a unique reference and exactly one ticket for each reviewed seat? [Completeness, Spec §FR-007, §FR-008]
- [x] CHK004 Is the seat exclusivity rule scoped to one screening, with availability independent across screenings in the same auditorium? [Consistency, Spec §FR-004, §FR-008, Edge Cases]

## Acceptance Criteria Quality — Concurrent Bookings

- [x] CHK005 Do the requirements distinguish a guest's provisional seat selection from a confirmed booking when two guests select the same seat? [Consistency, Spec §FR-005, §FR-009, Assumptions]
- [x] CHK006 Does the concurrency acceptance criterion specify the number of trials, the competing selections, and the expected counts of successful reservations, duplicate bookings, and tickets from the rejected attempt? [Measurability, Spec §SC-002]
- [x] CHK007 Is the expected outcome explicit for a partial overlap, including that the rejected guest's non-overlapping seats remain available? [Coverage, Spec §FR-009, §SC-002]
- [x] CHK008 Is it specified whether simultaneous valid confirmations for disjoint seats may both succeed? [Gap, Spec §FR-009, §SC-002]

## Non-Functional Requirements — Persistence

- [x] CHK009 Does the restart requirement enumerate what survives, including the original reference, its tickets, and availability for the same screening? [Completeness, Spec §FR-008, Clarifications]
- [x] CHK010 Does the restart scenario distinguish receipt access in the original guest session from seat availability in a fresh session, and is that distinction consistent with the web contract? [Consistency, Spec §FR-008, User Story 3]
- [x] CHK011 Do the local demo requirements distinguish repeated setup of the same instance from intentionally starting a fresh demo, and state which action preserves existing reservations? [Gap, Spec §FR-008, §FR-012]

## Requirement Clarity — Idempotency

- [x] CHK012 Is “the same confirmation” defined well enough to distinguish a retry from a new attempt with different seats, a different screening, or a different guest? [Ambiguity, Spec §FR-010]
- [x] CHK013 Do the requirements specify one reservation and one original reference for repeated submissions of the same attempt, including submissions that arrive together? [Coverage, Spec §FR-008, §FR-010]
- [x] CHK014 Is the expected result explicit when the booking succeeded but the guest never received the response, including a retry after restart or after the screening starts? [Coverage, Spec §FR-008–010]

## Scenario Coverage — Failure Recovery

- [x] CHK015 Do the failure requirements define an all-or-nothing outcome, including no reservation, no tickets, and no change to seat availability when recording fails partway? [Completeness, Spec §FR-009, Edge Cases]
- [x] CHK016 Are recovery actions defined separately for invalid input, a screening that has started, a seat conflict, and a temporary recording failure? [Coverage, Spec §FR-009, Edge Cases]
- [x] CHK017 Does the seat-conflict scenario specify which seats the guest is told became unavailable and what updated availability the guest uses to choose again? [Clarity, Spec §FR-009, User Story 3]
- [x] CHK018 Do the requirements distinguish retrying an unchanged confirmation after a temporary failure from submitting a new confirmation after changing seats? [Consistency, Spec §FR-007, §FR-009, §FR-010]

## Notes

- Leave items unchecked while they need review, clarification, or correction. Record findings next to the applicable item.
- Checklist markers record requirements review. `$speckit-implement` reads them as a gate and does not modify them.
- The [general requirements checklist](requirements.md) follows the separate `$speckit-specify` and `$speckit-clarify` workflow.
