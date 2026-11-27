# CineBook Constitution

## Core Principles

### I. Simplicity

Each change MUST use the simplest design that satisfies the specification.
New dependencies and abstractions MUST have a documented justification tied to
a current requirement. Work MUST stay within the scope of the specification.

### II. Code Quality

Code MUST use descriptive names and focused modules with clear responsibilities.
Changes MUST reuse existing logic where it meets the requirement and keep business
rules readable and independently testable.

### III. Testing

Automated tests MUST cover critical business logic and its edge cases, including
expected behavior, boundary conditions, and failure paths. A fix to critical
business logic MUST include a regression test that would have caught the defect.
The automated test suite MUST pass before changes are merged.

### IV. Data Integrity

The application MUST validate inputs at its boundaries and enforce data
invariants wherever state changes. Invalid state transitions MUST be rejected.
If an operation fails partway through, it MUST leave stored data in a consistent
state.

### V. User Experience

The interface MUST make available actions and their outcomes clear. Errors MUST
tell users what went wrong and how to recover when recovery is possible. The
interface MUST remain usable across supported viewport sizes, support keyboard
operation, and expose meaningful labels and status messages to assistive
technology.

## Local Demonstration

CineBook MUST be demonstrable on a local machine without relying on external
services. The project MUST document how to start and exercise the demo locally
and provide any data required to complete it. Reviewers MUST be able to verify
the demo with external services unavailable.

## Development Workflow

Specifications MUST assign stable identifiers to requirements. Each
implementation change MUST reference the requirements it satisfies, and each
verification test MUST reference the requirements it covers. Reviews MUST verify
that a reader can follow each requirement to its implementation and verification
evidence. When a requirement changes, the implementation, tests, and traceability
references MUST be reviewed and updated as needed.

## Governance

This constitution takes precedence over conflicting project guidance. Project
maintainers MUST verify compliance in specification, plan, and code reviews and
resolve violations before approving the work.

Amendment proposals MUST document the rationale, affected principles or sections,
and any steps needed to bring existing work into compliance. Project maintainers
MUST approve amendments and record the new version and amendment date.

Use a MAJOR version for incompatible changes to governance or principles, a MINOR
version for new principles or materially expanded requirements, and a PATCH
version for clarifications that preserve existing obligations.

**Version**: 1.0.0 | **Ratified**: 2026-11-27 | **Last Amended**: 2026-11-27
