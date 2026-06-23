---
name: impact-analyzer
description: >
  Analyze a codebase to discover what components need to change, produce a
  repository impact map (spec diff), and generate structured tasks. Accepts
  a change request or design doc as input, scans the codebase, and outputs
  a human-reviewable impact map grounded in real file paths and symbols.
metadata:
  category: IDE & Skills
---

# impact-analyzer

Takes a high-level goal and turns it into a concrete, codebase-grounded plan.
This skill bridges the gap between "I know what I want" and "I know exactly
which files, symbols, and patterns to change."

Implements Phase 1 (Repository Impact Map) from the harness engineering
workflow: the AI scans actual code before planning, and a human reviews the
map before any implementation begins.

## When To Use

- User has a change request or feature goal but does not know which components
  to modify.
- User has a design doc or architecture spec but needs to identify the concrete
  files and modules affected by a new change.
- Before starting a new feature batch in a repo that already has the harness
  scaffolding (from `creator`).
- Any time a spec diff (`spec-diff.md`) is empty or stale and needs regeneration.

## Prerequisites

The target repository should already have harness scaffolding (AGENTS.md,
feature_list.json, etc.). If not, run `creator` first.

## Related Skills

| Skill | Purpose | When to invoke |
|-------|---------|---------------|
| `orchestrator` | Entry point, routing | When unsure where to start |
| `creator` | Copy templates, set up boundaries | Once at project start |
| `researcher` | Research best practices | When user has no design |
| `design-generator` | Capability -> design | Before impact analysis |
| `impact-analyzer` | Design -> spec diff -> tasks | Before each feature batch |
| `contract-divider` | Spec diff -> contracts + dependency graph | After impact analysis |
| `workflow` | Run planner/generator/evaluator loop | Every coding session |

## Workflow Overview

```
Input: change-request.md or design doc or verbal goal
    |
Step 1: Understand the goal
    |
Step 2: Scan codebase architecture
    |
Step 3: Assess size --> small? --> single spec diff
    |                   large? --> Step 3b: batch breakdown
    |
Step 4: Produce repository impact map (spec-diff.md, per batch)
    |
Step 5: Human review checkpoint  <-- MANDATORY
    |
Step 6: Generate structured tasks --> feature_list.json
    |
Step 7: Validate tasks (test steps, file paths, completeness)
    |
Output: approved spec-diff.md + populated feature_list.json
        (if multi-batch: batch plan with ordered spec diffs)
```

---

## Step 1: Understand The Goal

**Entry condition:** User invokes this skill with a change request.

**Target state:** `Goal Understood`

### 1a. Locate the input

Check for input in this priority order:

1. `change-request.md` in repo root (filled in by user)
2. A design doc path provided by the user
3. A verbal description in the conversation

### 1b. Parse the goal

Extract from the input:

- **What** should be different after this work is done
- **Why** this change is needed
- **Constraints** -- what must NOT change
- **Acceptance criteria** -- how to know it is done
- **Existing references** -- architecture docs, design docs, specs in the repo

If the input is a detailed architecture/design spec, also extract (or record as open questions) the design dimensions that frequently drive cross-component changes:

- Components and responsibilities
- Interfaces/contracts (APIs, internal service interfaces, events)
- Persisted state (schema/structure, versioning, upgrade/back-compat)
- Telemetry/metrics (schema, tag dimensions, cardinality/storage risks)
- Background lifecycle/state machines (triggers, throttling/workload control)
- Error handling/fault tolerance and reconciliation behavior
- Threading/scheduling and resource footprint (memory/capacity estimates)
- Serviceability (logging, probes/health checks, service tools/procedures)
- Acceptance test coverage expectations (unit/integration/perf/upgrade/automation)
- Limits/unsupported scenarios and corner cases

### 1c. If no input exists

If there is no change-request.md and the user has not stated a goal:

> **CHECKPOINT:** "I need to understand what you want to change before I can
> analyze the codebase. You can either:
> 1. Fill in `change-request.md` in the repo root
> 2. Tell me your goal and constraints now
> 3. Point me to a design doc in the repo"

Do not proceed without a clear goal. Vague in, vague out.

---

## Step 2: Scan Codebase Architecture

**Entry condition:** Goal is understood.

**Target state:** `Codebase Mapped`

### 2a. Read existing architecture docs

If the repo has any of these, read them first:

- `AGENTS.md`, `CLAUDE.md` -- for project overview and boundaries
- `ARCHITECTURE.md`, `docs/ARCHITECTURE.md` -- for system map
- `docs/design-docs/` -- for design decisions
- `docs/product-specs/` -- for product behavior specs
- `README.md` -- for project overview
- `package.json`, `Cargo.toml`, `pyproject.toml` -- for dependencies

### 2b. Map the module structure

Scan the codebase to identify:

- **Modules / packages / directories** and what each owns
- **Entry points** -- main files, route handlers, CLI commands
- **Key types and interfaces** -- the contracts between modules
- **Test locations** -- where tests live and what framework they use
- **Existing patterns** -- how similar features were implemented before

Use search tools (grep, find, symbol search) to ground this in real code.
Do not guess at file paths or symbol names.

### 2c. Trace the change surface

For the stated goal, identify:

- Which modules are **directly affected** (need code changes)
- Which modules are **indirectly affected** (need test updates, type changes)
- Which modules are **explicitly unaffected** (should not be touched)
- What **existing patterns** the new code should follow
- What **dependencies** exist between the affected modules

---

## Step 3: Assess Size And Batch Strategy

**Entry condition:** Codebase is mapped and change surface is traced.

**Target state:** `Batch Strategy Decided`

### 3a. Estimate scope

Count the changes identified in Step 2:

| Metric | Small | Medium | Large |
|--------|-------|--------|-------|
| Files affected | <= 5 | 6-15 | > 15 |
| Features / tasks | 1-3 | 4-8 | > 8 |
| Modules touched | 1-2 | 3-5 | > 5 |

### 3b. Decide: single pass or multi-batch

- **Small**: Produce a single spec diff. Proceed to Step 4.
- **Medium or Large**: Offer batch breakdown to the user.

> **CHECKPOINT:** "This design affects ~[N] files across [M] modules with
> ~[K] distinct features. I recommend breaking this into [B] batches.
>
> Which batching strategy do you prefer?
>
> **(A) Dependency-based batches**
> Foundation first (types, interfaces), then core logic (services),
> then integration (routes, handlers), then UI/presentation.
> Each batch builds on the previous one.
>
> **(B) Feature-slice batches**
> Each batch delivers one user-visible outcome, cutting vertically
> through all layers. Batches are more independent but may touch
> the same files.
>
> **(C) Single pass anyway**
> Do it all in one spec diff (not recommended for large changes)."

### 3c. Dependency-based breakdown

If user picks (A):

1. Group changes by layer:
   - **Batch 1: Foundation** -- types, interfaces, shared utilities, config
   - **Batch 2: Core** -- services, business logic, data access
   - **Batch 3: Integration** -- routes, handlers, IPC, API endpoints
   - **Batch 4: Presentation** -- UI components, views, styling
   - **Batch 5: Polish** -- e2e tests, documentation, cleanup

2. Each batch gets its own spec diff file:
   `spec-diff-batch-01.md`, `spec-diff-batch-02.md`, etc.

3. The original `spec-diff.md` becomes the batch index:
   ```markdown
   # Batch Plan

   | Batch | Focus | Files | Depends on | Status |
   |-------|-------|-------|-----------|--------|
   | 1 | Foundation (types, interfaces) | 3 | none | not_started |
   | 2 | Core (services, logic) | 5 | batch 1 | not_started |
   | 3 | Integration (routes, API) | 4 | batch 2 | not_started |
   | 4 | UI (components, views) | 3 | batch 3 | not_started |
   ```

### 3d. Feature-slice breakdown

If user picks (B):

1. Group changes by user-visible outcome:
   - **Batch 1: [Feature A]** -- all layers needed for feature A
   - **Batch 2: [Feature B]** -- all layers needed for feature B
   - **Batch 3: [Feature C]** -- shared refinements, integration tests

2. Identify shared dependencies between slices. If slices share a dependency,
   put the dependency in the first batch that needs it.

3. Same file structure: per-batch spec diffs + batch index.

### 3e. Record the batch plan

Write the batch plan to `spec-diff.md` as the index. Each batch will get
its own spec diff file produced in Step 4.

For single-pass (small changes), skip this step entirely.

---

## Step 4: Produce Repository Impact Map

**Entry condition:** Batch strategy decided (or single-pass for small changes).

**Target state:** `Spec Diff Drafted`

For multi-batch: produce the spec diff for the current batch only.
For single-pass: produce one spec diff covering everything.

### 4a. Write the spec diff

Fill in `spec-diff.md` (or `spec-diff-batch-NN.md` for multi-batch) with
the analysis results.
Every entry must include:

- **Real file paths** that exist in the codebase
- **Real symbol names** (functions, types, classes) found during scanning
- **Patterns to follow** referencing actual working code
- **Current state** of each affected module
- **Proposed changes** grouped by module

When the input design is a detailed architecture/design spec (especially one that defines persistence, telemetry/metrics, or cross-component workflows), also capture these in the spec diff as first-class items (not buried in notes):

- **Components and responsibilities**: what each component owns, and the boundaries between them
- **Persisted state**: storage location, schema/structure, versioning/upgrade considerations, and size/footprint estimates
- **Interfaces and contracts**: APIs/endpoints, internal service interfaces, event formats, query semantics, readiness/health signals
- **Telemetry/metrics**: what is emitted/published, tag dimensions, counter definitions, cardinality/storage risks, dashboards/alerts dependencies
- **Lifecycle/state machines**: background jobs, triggers, throttling/workload controls, error handling and reconciliation behavior
- **Serviceability**: logging, probes/health checks, service tools/procedures
- **Test coverage mapping**: unit/integration/perf/upgrade/automation expectations derived from the design

### 4b. Spec diff format

```markdown
# Spec Diff -- Repository Impact Map

## Feature Summary
[one sentence]

## Repositories

### [repo-name] -- [module/area]

**Current state:**
[what exists today]

**Proposed changes:**
- `src/services/user-service.ts` -- Add `exportCSV()` method following
  the pattern in `exportJSON()` at line 142
- `src/routes/users.ts` -- Add GET /api/v2/users/export endpoint following
  the pattern in `src/routes/sboms.ts:exportHandler()`

**Patterns to follow:**
- Follow `SbomService.exportJSON()` for serialization structure
- Reuse `QueryResult<T>` from `src/shared/types.ts`

**Test impact:**
- Add integration test in `tests/services/user-service.test.ts`
- Add route test in `tests/routes/users.test.ts`

**Dependencies:**
- Depends on `UserService` being injectable (already is)

**Risks:**
- CSV serialization for nested objects needs flattening strategy

## Out Of Scope
[what this does NOT touch]

## Open Questions
[anything needing human decision]
```

### 4c. Quality gates for the spec diff

Before presenting for review, validate:

- [ ] Every file path listed exists in the codebase (verify with `ls` or `find`)
- [ ] Every symbol name referenced is real (verify with grep/search)
- [ ] Every "pattern to follow" points to working code
- [ ] Test impact section is not empty
- [ ] Out of scope section is not empty
- [ ] Scope is narrow enough for one focused implementation pass

If any gate fails, fix the spec diff before presenting it.

---

## Step 5: Human Review Checkpoint

**Entry condition:** Spec diff passes quality gates.

**Target state:** `Spec Diff Approved`

> **CHECKPOINT:** "Here is the repository impact map. Please review before I
> generate implementation tasks.
>
> Key questions:
> - Are the affected modules correct?
> - Are any modules missing?
> - Is the scope right (not too broad, not too narrow)?
> - Do the referenced patterns make sense?
> - Are there risks I missed?"

**This checkpoint is mandatory.** Do not skip it. Do not auto-approve.

The entire point of the impact map is to catch structurally incorrect plans
early -- before they produce code that compiles but solves the wrong problem.

### 5a. Handle feedback

If the human requests changes:

1. Update `spec-diff.md` with corrections
2. Re-run quality gates
3. Present updated map for re-review
4. Repeat until approved

### 5b. Record approval

Update the review checklist at the bottom of `spec-diff.md` with the
approver name and date.

---

## Step 6: Generate Structured Tasks

**Entry condition:** Spec diff is approved by human.

**Target state:** `Tasks Generated`

### 6a. Create one task per change unit

For each change in the spec diff, produce a task following the structured
template format:

```markdown
## Repository
[single repo name]

## Description
[one-sentence summary]

## Files to Modify
- `path/to/file.ts` -- [what to change]

## Implementation Notes
Follow the existing [pattern] in `path/to/example`. Reuse [Type] from
`path/to/types`.

## Acceptance Criteria
- [ ] [observable outcome 1]
- [ ] [observable outcome 2]
- [ ] No regressions in existing functionality

## Test Requirements
- [ ] [test type] in `path/to/tests/` following existing patterns
- [ ] [e2e test if applicable]
```

### 6b. Write to feature_list.json

Convert each task into a feature entry:

```json
{
  "id": "feature-001",
  "priority": 1,
  "area": "[module area]",
  "title": "[task title]",
  "user_visible_behavior": "[what user sees]",
  "status": "not_started",
  "verification": [
    "[acceptance criterion 1]",
    "[acceptance criterion 2]"
  ],
  "evidence": [],
  "notes": "See spec-diff.md for full context. See task-template.md for implementation details."
}
```

### 6c. Order by dependency

Set priority so that:

1. Foundation changes come first (types, interfaces, shared utilities)
2. Core logic changes come next (services, business logic)
3. Integration points follow (routes, handlers, IPC)
4. UI and presentation come last
5. Tests can be interleaved or batched at the end

---

## Step 7: Validate Tasks

**Entry condition:** Tasks are written to feature_list.json.

**Target state:** `Tasks Validated`

### 7a. Completeness check

For each task, verify:

- [ ] Has at least one file path in "Files to Modify"
- [ ] Has at least one acceptance criterion
- [ ] Has at least one test requirement (this is NOT optional)
- [ ] Implementation notes reference a real pattern or symbol
- [ ] Priority ordering respects dependencies

### 7b. Test coverage check

If any task is missing test requirements:

> **WARNING:** Task "[title]" has no test requirements. Every task must include
> test steps. Add at least one of:
> - Unit test for the changed function/method
> - Integration test for the changed module
> - E2E test for user-visible behavior changes

Do not proceed until every task has test requirements. This is a hard gate.

### 7c. Final summary

Print a summary:

```
Spec diff: approved
Tasks generated: N
All tasks have test requirements: yes/no
Priority ordering: [list]
Ready for workflow: yes/no
```

---

## Step 8: Handoff To Contract Extraction (If Applicable)

**Entry condition:** Tasks are validated and the spec-diff affects multiple
modules with cross-component interfaces.

**Target state:** `Ready For Contract Extraction`

If the spec-diff is medium or large (> 3 files, multiple modules), and there
are cross-component interfaces between the change units, recommend running
`contract-divider` before starting implementation:

> **HANDOFF:** "This spec-diff has cross-component interfaces. I recommend
> extracting interface contracts and building a dependency graph before
> implementation.
>
> Invoke: `contract-divider`
>
> This will produce `contracts.md` and `dependency-graph.md`, assign execution
> waves, and map tasks to generator sub-agents.
>
> Skip if: all changes are in a single module with no cross-component
> interfaces."

If the change is small (<=3 files, no cross-component interfaces), skip
contract extraction and hand off directly to `workflow`.

---

## Pitfalls

| Pitfall | Correct Approach |
|---------|-----------------|
| Guessing file paths without checking | Always verify paths exist with search tools |
| Referencing patterns that don't exist | Grep for the symbol name before citing it |
| Generating tasks without test steps | Hard gate: every task must have test requirements |
| Skipping human review | The checkpoint is mandatory, never auto-approve |
| Making the spec diff too broad | One focused implementation pass per spec diff |
| Proceeding with open questions unresolved | Flag them and wait for human answers |
| Skipping contract extraction for multi-module changes | Route through contract-divider for cross-component work |

---

## Reference

- [Harness Engineering: Structured Workflows (Red Hat)](https://developers.redhat.com/articles/2026/04/07/harness-engineering-structured-workflows-ai-assisted-development)
- Template files: `spec-diff.md`, `task-template.md`, `change-request.md` in repo root
- Contract extraction: `contract-divider` (for multi-component changes)
- Related: `creator` (scaffolding), `researcher` (research), `workflow` (execution loop)
