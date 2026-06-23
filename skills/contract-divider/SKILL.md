---
name: contract-divider
description: >
  Decompose an approved spec-diff into discrete change units with interface
  contracts and a dependency graph. Produces contracts.md, dependency-graph.md,
  and updates feature_list.json with sub-task breakdown and execution wave
  ordering. Use after impact analysis and before the workflow loop.
metadata:
  category: IDE & Skills
---

# contract-divider

Bridges the gap between "I have an approved spec-diff" and "I have a structured
execution plan with contracts between components." This skill takes the flat
list of proposed changes from the impact analyzer and produces three things:

1. **Interface contracts** between every pair of components that must interact.
2. **A dependency graph** that makes the build order explicit.
3. **Execution waves** so generator sub-agents know what to implement first
   and what can run in parallel.

After this skill runs, every generator sub-agent knows exactly what interfaces
to implement, what invariants to uphold, and in what order to execute. No
ambiguity, no implicit assumptions between modules.

## When To Use

- After `spec-diff.md` is approved by a human (output of
  `impact-analyzer`).
- Before starting `workflow`.
- When the spec-diff affects multiple modules that need to interact through
  shared interfaces (types, APIs, events, shared state).
- When the change is medium or large (> 5 files affected, > 3 features,
  or > 2 modules touched).

## When To Skip

- **Small changes** (<= 3 files, 1-2 features) that live within a single
  module and do not introduce cross-component interfaces. Go straight to
  `workflow`.
- Changes that only add tests, documentation, or configuration with no new
  inter-module contracts.

## Prerequisites

1. Approved `spec-diff.md` (or `spec-diff-batch-NN.md`) from
   `impact-analyzer`. The spec-diff must have passed its
   human review checkpoint.
2. Harness scaffolding must exist (`AGENTS.md`, `feature_list.json`, etc.).
   If not, run `creator` first.

## Related Skills

| Skill | Purpose | When to invoke |
|-------|---------|---------------|
| `orchestrator` | Entry point, routing, flow guide | When unsure where to start |
| `creator` | Copy templates, set up boundaries | Once at project start |
| `researcher` | Deep-dive research on unknowns | When a design needs external context |
| `design-generator` | Capability -> design | Before impact analysis |
| `contract-divider` | **Spec-diff -> contracts + waves (THIS SKILL)** | After impact analysis, before workflow |
| `impact-analyzer` | Design -> spec diff -> tasks | Before each feature batch |
| `workflow` | Run planner/generator/evaluator loop | Every coding session |

## Workflow Overview

```
Input: approved spec-diff.md
    |
Step 1: Parse spec-diff into change units
    |
Step 2: Classify each unit by type
    |
Step 3: Extract interface contracts
    |
Step 4: Build dependency graph
    |
Step 5: Assign execution waves
    |
Step 6: Human review checkpoint  <-- MANDATORY
    |
Step 7: Update feature_list.json
    |
Output: contracts.md + dependency-graph.md + updated feature_list.json
```

---

## Step 1: Parse Spec-Diff Into Change Units

**Entry condition:** Approved spec-diff exists (human-reviewed).

**Target state:** `Change Units Identified`

### 1a. Read the spec-diff

Open `spec-diff.md` (or the per-batch variant `spec-diff-batch-NN.md`).
Locate every "Proposed changes" section.

### 1b. Create discrete change units

For each entry under "Proposed changes," extract a discrete **change unit**.
A change unit is the smallest independently testable piece of work -- it
produces a verifiable outcome on its own.

For each unit, record:

| Field | Description |
|-------|-------------|
| `id` | Unique identifier, e.g. `CU-001` |
| `description` | One-sentence summary of the change |
| `files` | List of file paths affected (from spec-diff) |
| `module` | Module or package area (e.g. `services`, `routes`, `ui`) |
| `symbols` | Key types, functions, or endpoints touched |

### 1c. Verify against codebase

For every file path and symbol listed in a change unit, verify it exists
in the codebase using search tools. If a path is new (file to be created),
verify the parent directory exists.

Do not proceed with unverified paths. Fix or flag them first.

---

## Step 2: Classify Each Unit By Type

**Entry condition:** Change units identified and verified.

**Target state:** `Units Classified`

### 2a. Assign a classification

Classify each change unit into one of these categories:

| Classification | What it covers | Examples |
|---------------|----------------|----------|
| `structure` | Types, schemas, models, config | TypeScript interfaces, DB schemas, shared types |
| `api` | Routes, handlers, middleware, endpoints | REST endpoints, GraphQL resolvers, RPC handlers |
| `logic` | Services, business logic, data access | Service classes, utility functions, algorithms |
| `test` | Tests, fixtures, mocks | Unit tests, integration tests, test helpers |
| `ui` | Components, views, styles | React components, CSS modules, templates |
| `infra` | Build, deploy, config, CI | Dockerfile, webpack config, CI pipeline |

A unit may have a secondary classification if it spans two areas (e.g.
`structure` + `api`). Use the primary classification for wave assignment
and the secondary for sub-agent hints.

### 2b. Map classifications to sub-agent assignments

| Classification | Recommended sub-agent focus | Notes |
|---------------|----------------------------|-------|
| `structure` | Foundation generator | Must complete before dependents |
| `api` | Integration generator | Depends on structure units |
| `logic` | Core generator | Depends on structure, may depend on api contracts |
| `test` | Test generator | Can often run in parallel with its target unit |
| `ui` | Presentation generator | Depends on api and logic units |
| `infra` | Infrastructure generator | Often independent; schedule early if others depend on it |

This mapping is advisory. The actual sub-agent assignment is finalized in
Step 5 after the dependency graph reveals the true execution order.

---

## Step 3: Extract Interface Contracts

**Entry condition:** Units classified.

**Target state:** `Contracts Extracted`

### 3a. Identify cross-unit dependencies

For each pair of change units, determine if they share a dependency:

- Unit A produces a type that Unit B consumes.
- Unit A exposes an endpoint that Unit B calls.
- Unit A writes to a store that Unit B reads from.
- Unit A emits an event that Unit B handles.
- Unit A defines or changes a persisted schema/state record that Unit B reads/writes.
- Unit A publishes telemetry/metrics that Unit B (or external dashboards/alerts) depend on.
- Unit A runs a background lifecycle/state machine that other units assume for readiness/health.

If two units interact, they need a contract.

### 3b. Define each contract (detailed behavioral specification)

For every cross-unit interaction, write a **complete behavioral contract**.
The contract must leave nothing for the AI to guess. It specifies exact types,
exact return values, exact error cases, and step-by-step behavior.

Use the full contract template from `contracts.md`. Every contract MUST include
ALL of the following sections:

```markdown
### Contract: [CU-XXX] -> [CU-YYY]

#### Parties
- **Provider:** [CU-XXX] -- [description of what it produces]
- **Consumer:** [CU-YYY] -- [description of what it consumes]
- **Owner:** [which sub-agent implements the provider side]

#### Interface Signature
[Exact typed method/endpoint signature in the project's language]
- Method name, all parameters with types, return type
- If an API endpoint: HTTP method, path, query params, request body schema

#### Request / Input Schema
[Table: Parameter | Type | Required | Default | Constraints | Description]
- Every parameter, even optional ones
- Exact type names (not "object" -- the actual interface name)
- Constraints (min/max length, allowed values, format)

#### Response / Output Schema
**Success:**
[Table: Field | Type | Nullable | Description]

**Error cases:**
[Table: Condition | Error Type/Code | Message Pattern | Recovery]
- Every error case the consumer might see
- Exact error codes and message patterns

#### Behavioral Specification
[Numbered steps: what happens when this interface is called]
1. Validate inputs: [exact validation rules]
2. Apply defaults: [which defaults, what values]
3. Execute logic: [step by step]
4. Return result: [exact return shape]

#### State & Side Effects
- State changes: [list, or "None"]
- Database writes: [list, or "None"]
- Events emitted: [list, or "None"]
- Cache effects: [list, or "None"]

#### Invariants
[Numbered list of what must ALWAYS be true]
- At least 3 invariants per contract
- Include both positive invariants ("X is always true")
  and negative invariants ("Y never happens")

#### Preconditions
[What must be true BEFORE this interface can be called]

#### Postconditions
[What is guaranteed AFTER successful return]

#### Verification
[Table: Test | Type | Description | Key assertion]
- At least one unit test and one integration test per contract
- Key assertion must be specific (not "it works")

#### Dependencies
- Depends on: [other contracts]
- Depended on by: [other contracts]
```

**Why this level of detail?** Without exact types, error cases, and behavioral
steps, the generator AI will guess -- and different sub-agents will guess
differently, causing integration failures. The contract eliminates guesswork.

### 3c. Write contracts to contracts.md

Create (or update) `contracts.md` in the repo root with all contracts.
Group contracts by provider module for readability.

### 3d. Write end-to-end flow

After defining individual contracts, write at least one **end-to-end flow**
section in `contracts.md` showing how contracts chain together for a complete
user-facing behavior. This catches integration gaps that individual contracts
miss.

The flow must include:
- A step-by-step diagram showing which contract handles each step
- The happy path narrative
- At least 2 error paths showing which contract catches each error

### 3e. Validate contracts

Before proceeding, verify:

- [ ] No circular dependencies between contracts (A -> B -> A)
- [ ] Every cross-unit interface has a contract (no implicit assumptions)
- [ ] Every contract has a complete interface signature (not just a name)
- [ ] Every contract has request/response schemas with exact types
- [ ] Every contract lists all error cases with codes and messages
- [ ] Every contract has a behavioral specification (numbered steps)
- [ ] Every contract has at least 3 invariants
- [ ] Every contract has preconditions and postconditions
- [ ] Every contract has specific verification tests with key assertions
- [ ] Every contract declares its dependencies on other contracts
- [ ] At least one end-to-end flow is documented
- [ ] State and side effects are explicitly documented (even if "none")
- [ ] All file paths and symbol names in contracts are verified

If circular dependencies are detected, escalate to the user immediately:

> **CHECKPOINT:** "I found a circular dependency between [CU-XXX] and
> [CU-YYY]. This means they depend on each other, which prevents clean
> wave ordering. Options:
> 1. Merge them into a single change unit
> 2. Extract the shared interface into a new foundation unit
> 3. Break the cycle by inverting one dependency (dependency injection)
>
> Which approach do you prefer?"

---

## Step 4: Build Dependency Graph

**Entry condition:** Contracts extracted and validated.

**Target state:** `Graph Built`

### 4a. Construct the directed graph

Build a directed acyclic graph (DAG):

- **Nodes** are change units (CU-001, CU-002, ...).
- **Edges** point from dependency to dependent ("CU-001 must complete before
  CU-003" means an edge from CU-001 to CU-003).

### 4b. Detect cycles

Run a topological sort on the graph. If a cycle is detected, it should
have been caught in Step 3e. If it was not, stop and escalate to the user.

### 4c. Write the graph to dependency-graph.md

Create (or update) `dependency-graph.md` in the repo root. Include:

1. A **Mermaid diagram** of the full graph:

````markdown
## Dependency Graph

```mermaid
graph TD
    CU-001["CU-001: User types & schemas"]
    CU-002["CU-002: Export service"]
    CU-003["CU-003: Export API endpoint"]
    CU-004["CU-004: Export UI component"]
    CU-005["CU-005: Export integration tests"]

    CU-001 --> CU-002
    CU-001 --> CU-003
    CU-002 --> CU-003
    CU-003 --> CU-004
    CU-002 --> CU-005
    CU-003 --> CU-005
```
````

2. A **text summary** of each node and its direct dependencies:

```markdown
## Node Summary

| Unit | Description | Depends on | Depended on by |
|------|-------------|-----------|----------------|
| CU-001 | User types & schemas | (none) | CU-002, CU-003 |
| CU-002 | Export service | CU-001 | CU-003, CU-005 |
| CU-003 | Export API endpoint | CU-001, CU-002 | CU-004, CU-005 |
| CU-004 | Export UI component | CU-003 | (none) |
| CU-005 | Export integration tests | CU-002, CU-003 | (none) |
```

### 4d. Identify the critical path

The critical path is the longest chain of sequential dependencies in the
graph. Record it in `dependency-graph.md`:

```markdown
## Critical Path

CU-001 -> CU-002 -> CU-003 -> CU-004 (4 units, sequential)

This is the minimum number of sequential steps. All other units can be
parallelized around this path.
```

The critical path determines the minimum number of waves.

---

## Step 5: Assign Execution Waves

**Entry condition:** Graph built, critical path identified.

**Target state:** `Waves Assigned`

### 5a. Compute waves

Assign each unit to a wave using topological layering:

- **Wave 1:** Units with no dependencies (in-degree 0). These are the
  foundation -- types, schemas, shared config.
- **Wave 2:** Units whose dependencies are all in Wave 1.
- **Wave N:** Units whose dependencies are all in Waves 1 through N-1.

Units in the same wave have no dependencies on each other and **can execute
in parallel**.

### 5b. Record wave assignments

Add a wave assignment table to `dependency-graph.md`:

```markdown
## Execution Waves

| Wave | Units | Can parallelize | Focus |
|------|-------|----------------|-------|
| 1 | CU-001 | -- | Foundation: types, schemas |
| 2 | CU-002 | -- | Core: export service |
| 3 | CU-003 | -- | Integration: API endpoint |
| 4 | CU-004, CU-005 | Yes (independent) | UI + tests |
```

### 5c. Annotate parallel opportunities

For each wave with multiple units, explicitly note:

- These units are independent of each other.
- They can be assigned to separate generator sub-agents.
- They share no contracts with each other (only with prior waves).

### 5d. Validate wave correctness

Verify that no unit in Wave N depends on another unit in Wave N or a later
wave. If this invariant is violated, the wave assignment is wrong -- recompute.

---

## Step 6: Human Review Checkpoint

**Entry condition:** Contracts, graph, and waves are complete.

**Target state:** `Plan Approved`

> **CHECKPOINT:** "I have decomposed the spec-diff into change units with
> interface contracts and execution waves. Please review before I proceed.
>
> **Summary:**
> - Change units: [N] total
> - Interface contracts: [M] total
> - Execution waves: [W] total
> - Critical path: [list]
> - Parallel opportunities: [describe]
>
> **Key questions:**
> 1. Are the interface contracts correct and complete?
> 2. Are there missing interfaces between modules?
> 3. Is the execution wave ordering sensible?
> 4. Should any units be merged or split further?
>
> Files to review:
> - `contracts.md` -- all interface contracts
> - `dependency-graph.md` -- graph, waves, critical path"

**This checkpoint is mandatory.** Do not auto-approve. The entire point of
contract decomposition is to catch interface mismatches before implementation
begins. A wrong contract produces code that compiles individually but fails
at integration.

### 6a. Handle feedback

If the human requests changes:

1. Update `contracts.md` with corrected or added contracts.
2. Re-derive the dependency graph if contracts changed.
3. Recompute waves if the graph changed.
4. Present the updated plan for re-review.
5. Repeat until approved.

### 6b. Record approval

Note the approval in `dependency-graph.md` with the approver and date.

---

## Step 7: Update feature_list.json

**Entry condition:** Plan approved by human.

**Target state:** `Features Updated`

### 7a. Add wave numbers

For each feature entry in `feature_list.json` that corresponds to a change
unit, add a `wave` field:

```json
{
  "id": "feature-001",
  "wave": 1,
  "priority": 1,
  ...
}
```

### 7b. Add sub-agent assignments

Add a `sub_agent` field based on the classification from Step 2:

```json
{
  "id": "feature-001",
  "wave": 1,
  "sub_agent": "foundation",
  "priority": 1,
  ...
}
```

### 7c. Add contract references

Update the `notes` field to reference relevant contracts:

```json
{
  "id": "feature-003",
  "wave": 3,
  "sub_agent": "integration",
  "priority": 3,
  "notes": "Implements CU-003. Contracts: CU-001->CU-003 (types), CU-002->CU-003 (service). See contracts.md."
}
```

### 7d. Align priority with wave ordering

Ensure the `priority` field in `feature_list.json` respects wave ordering:

- All Wave 1 features have lower priority numbers (higher priority) than
  Wave 2 features.
- Within the same wave, priority can be ordered by complexity or user
  preference.
- No feature in Wave N should have a higher priority (lower number) than
  a feature in Wave N-1.

### 7e. Final validation

Verify:

- [ ] Every change unit maps to exactly one feature entry
- [ ] Every feature entry has a `wave` field
- [ ] Every feature entry has a `sub_agent` field
- [ ] Priority ordering is consistent with wave ordering
- [ ] Contract references in notes are accurate

Print a summary:

```
Contract divider complete.

Change units: N
Interface contracts: M
Execution waves: W
Critical path length: P

Wave breakdown:
  Wave 1: [N1] units (foundation)
  Wave 2: [N2] units (core)
  Wave 3: [N3] units (integration)
  Wave 4: [N4] units (presentation + tests)

feature_list.json updated with wave, sub_agent, and contract references.
Ready for workflow.
```

---

## Pitfalls

| Pitfall | Correct Approach |
|---------|-----------------|
| Skipping this skill for medium/large changes | Without contracts, generator sub-agents make implicit assumptions that break at integration |
| Defining contracts without full behavioral specs | Every contract needs interface signatures, input/output schemas, error cases, behavioral steps, invariants, pre/postconditions, and verification tests. A name-only contract is worthless |
| Missing a cross-unit interface | Two units that share a file or symbol need a contract; grep for shared symbols |
| Circular dependencies in the graph | Detect early in Step 3e; resolve by merging units or extracting shared interfaces |
| Auto-approving the review checkpoint | The human review is mandatory; wrong contracts produce code that fails at integration |
| Wave assignments that violate dependencies | Always validate: no unit in Wave N depends on Wave N or later |
| Forgetting to update feature_list.json | The workflow skill reads wave and sub_agent fields; missing fields break ordering |
| Over-decomposing into too many tiny units | A change unit should be independently testable, not a single line change |

---

## Reference

- [Harness Engineering: Structured Workflows (Red Hat)](https://developers.redhat.com/articles/2026/04/07/harness-engineering-structured-workflows-ai-assisted-development)
- Output files: `contracts.md`, `dependency-graph.md` in repo root
- Input: `spec-diff.md` (from `impact-analyzer`)
- Downstream: `workflow` reads the updated `feature_list.json`
- Related: `impact-analyzer` (upstream), `workflow` (downstream)
