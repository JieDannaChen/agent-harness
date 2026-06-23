# Spec Diff -- Repository Impact Map

This document is the single source of truth for what changes are planned and
where they land. It must be reviewed by a human before any implementation begins.

The spec diff grounds downstream tasks in real codebase analysis. Every file
path, symbol name, and pattern reference below should come from actual code
inspection -- not guesses.

## How To Use

1. An agent (or human) scans the codebase and fills in the sections below.
2. A human reviews the impact map and approves, adjusts, or rejects it.
3. Only after approval does the generator produce structured tasks from this map.

If the codebase is too large for automated analysis, fill this in manually.
Focus on: which modules, which files, which patterns to follow.

---

## Feature Summary

<!-- One sentence describing the feature or change being planned. -->

## Repositories

<!-- List each repository affected. Most changes should target a single repo. -->

### [repository-name]

**Module / Area:** [which part of the codebase]

**Current state:**
<!-- What exists today that is relevant to this change. -->

**Proposed changes:**
<!-- List each change with the target file path. -->
- `path/to/file.ts` -- [what to add or modify]
- `path/to/other.ts` -- [what to add or modify]

**Interfaces & contracts (if applicable):**
- [APIs/endpoints/interfaces/events/state records that cross component boundaries]

**Persisted state & upgrade/migration (if applicable):**
- [Where state is persisted, schema/structure, versioning, upgrade/backward-compat considerations]

**Telemetry/metrics (if applicable):**
- [What is emitted/published, tag dimensions, counter definitions, cardinality/storage risks]

**Serviceability (if applicable):**
- [Logs, probes/health checks, service tools/procedures]

**Patterns to follow:**
<!-- Reference existing code the implementation should mimic. -->
- Follow the pattern in `path/to/example.ts` (`FunctionOrClassName`)
- Reuse types from `path/to/types.ts`

**Test impact:**
- [Unit/integration/perf/upgrade/automation test updates implied by the change]

**Dependencies:**
<!-- Other modules or repos this change depends on. -->

**Risks:**
<!-- What could go wrong. Known edge cases. -->

---

## Out Of Scope

<!-- Explicitly list what this change does NOT touch. -->

## Open Questions

<!-- Anything that needs human decision before implementation. -->

---

## Review Checklist

Before approving this spec diff:

- [ ] Every file path listed actually exists in the codebase.
- [ ] Every pattern reference points to real, working code.
- [ ] The scope is narrow enough for one focused implementation pass.
- [ ] Dependencies between changes are identified.
- [ ] Risks are acknowledged and acceptable.
- [ ] Out-of-scope items are clearly excluded.

**Approved by:** _______________  **Date:** _______________
