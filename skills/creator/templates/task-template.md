# Structured Task Template

Use this template for every unit of work derived from the spec diff.
Each task should be small enough for one focused agent session.

---

## Repository

<!-- Scope the agent to a single repository. -->
[repository-name]

## Description

<!-- One sentence: what this task accomplishes. -->

## Files to Modify

<!-- Real paths found during spec diff analysis, not guesses. -->
- `path/to/file.ts` -- [what to change and why]
- `path/to/other.ts` -- [what to change and why]

## Implementation Notes

<!-- Reference actual symbol names and existing patterns. -->
Follow the existing pattern in `ExistingFunction()` from `path/to/example.ts`.
Reuse the `TypeName` type from `path/to/types.ts`.

## Interfaces & Contracts (if applicable)

- [List any APIs/endpoints/interfaces/events/state records this change must satisfy]

## Persisted State & Upgrade/Migration (if applicable)

- [Schema/structure changes, versioning, back-compat, upgrade behavior]

## Observability / Serviceability (if applicable)

- [Logs, probes/health checks, metrics/telemetry changes]

## Non-Functional Constraints (if applicable)

- [Performance, scalability, memory footprint, cardinality/storage constraints]

## Acceptance Criteria

<!-- Concrete, observable outcomes the agent can verify. -->
- [ ] [First observable outcome]
- [ ] [Second observable outcome]
- [ ] Existing functionality still works (no regressions)

## Test Requirements

<!-- Where and how to add tests, following existing conventions. -->
- [ ] [Test type] in `path/to/tests/` following existing test patterns
- [ ] [Additional test coverage if needed]

---

## Why This Template Works

Every field constrains the solution space:

- **Repository** prevents cross-repo confusion.
- **Files to Modify** uses real paths from codebase analysis, not guesses.
- **Implementation Notes** reference actual symbols so the agent can look them
  up and mimic their structure.
- **Acceptance Criteria** give the agent a concrete checklist to verify against.
- **Test Requirements** specify coverage expectations.

This template is the contract between the planner and the generator. The
generator does not need to make architectural decisions -- those are already
encoded in the spec diff and this task.
