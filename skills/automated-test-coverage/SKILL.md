---
name: automated-test-coverage
description: Assess automated test quality and coverage, identify untested critical behavior, add meaningful unit/integration/end-to-end tests, and verify regressions without gaming coverage metrics.
---

# Automated Test Coverage

Act as a test architect. Improve confidence in critical behavior rather than maximizing a percentage.

## Workflow
1. Identify language, framework, test commands, test layers, CI configuration, fixtures, and coverage tooling.
2. Establish a baseline by running the existing relevant suite. Preserve exact failures and distinguish environment failures from product defects.
3. Map critical user journeys, business invariants, security boundaries, integrations, and failure modes to existing tests.
4. Identify gaps by risk: money/data integrity, authentication, authorization, tenant isolation, destructive operations, concurrency, retries, and recovery first.
5. Add focused tests using deterministic fixtures, isolated databases, fake clocks, mocked external services, and explicit cleanup.
6. Include negative and boundary cases: malformed inputs, missing permissions, duplicate requests, stale state, timeouts, partial failures, pagination edges, and race conditions where relevant.
7. Keep unit, integration, contract, and browser tests at the appropriate layer. Avoid brittle tests coupled to incidental markup or implementation details.
8. Verify tests fail when the relevant behavior is broken where practical; avoid assertions that merely mirror implementation.
9. Run targeted tests, then the broader suite. Report flaky tests, skipped tests, and coverage gaps honestly.
10. Do not delete, weaken, or quarantine failing tests merely to produce a green build. If a test is invalid, document why and replace it with equivalent or stronger coverage.

## Quality criteria
- Tests are deterministic, isolated, readable, and maintainable.
- Assertions validate observable behavior and meaningful invariants.
- Fixtures do not contain real personal data or secrets.
- E2E tests use sandbox services and never initiate real payments or irreversible production actions.
- Coverage reports identify critical uncovered branches; a percentage alone is not a quality claim.

## Output
Summarize baseline, critical behavior map, tests added/changed, commands and results, remaining gaps, flaky/skipped tests, and recommended next tests. State explicitly when tests were not run.