---
name: workflow
description: >
  Run the planner/generator/evaluator loop for AI-assisted development.
  Supports generator sub-agents (structure, API, test) dispatched by a
  coordinator. Configurable gates control where the loop pauses for human
  review. Includes progress tracking, constitutional governance, code style
  enforcement, and contract compliance checking.
metadata:
  category: IDE & Skills
---

# workflow

Runs the ongoing development loop: plan a feature, implement it, evaluate it,
and either accept or refine until it passes. This is the execution engine that
uses the harness files set up by `creator` and the spec diff
produced by `impact-analyzer`.

## When To Use

- Ready to start implementing features from `feature_list.json`.
- Resuming work after a session break.
- Any coding session in a repo that has the harness scaffolding.

## Prerequisites

1. Harness scaffolding exists (run `creator` if not).
2. `spec-diff.md` is filled in and approved (run `impact-analyzer`
   if not).
3. `feature_list.json` has tasks with status `not_started`.
4. `harness-constitution.yaml` defines governance rules (run `creator` if missing).
5. `code-style-rules.yaml` defines code style rules (run `creator` if missing).
6. `contracts.md` and `dependency-graph.md` are optional (from `contract-divider`).

## Related Skills

| Skill | Purpose | When to invoke |
|-------|---------|---------------|
| `orchestrator` | Entry point, routing | When unsure where to start |
| `creator` | Copy templates, set up boundaries | Once at project start |
| `researcher` | Research best practices | When user has no design |
| `design-generator` | Capability -> design | When starting from a vague idea |
| `impact-analyzer` | Design -> spec diff -> tasks | Before each feature batch |
| `contract-divider` | Spec diff -> contracts + dependency graph | After impact analysis |
| `workflow` | Run planner/generator/evaluator loop | Every coding session |

---

## The Loop

```
                    +------------------+
                    |  Select Feature  |  <-- highest priority, not_started
                    +--------+---------+
                             |
                    +--------v---------+
                    |     PLANNER      |  reads spec-diff + contracts
                    |  produce plan    |  writes to claude-progress.md
                    +--------+---------+
                             |
                    +--------v---------+
                    |   COORDINATOR    |  reads plan, dispatches sub-agents
                    |  (if sub-agents  |  validates output, combines results
                    |   enabled)       |  updates progress
                    +--------+---------+
                             |
              +--------------+----------------+
              |              |                |
        +-----v-----+ +-----v-----+ +--------v-------+
        | Structure  | |   API     | |     Test       |
        | Agent      | |  Agent    | |    Agent       |
        +-----+------+ +-----+-----+ +--------+-------+
              |              |                |
              +--------------+----------------+
                             |
                    +--------v---------+
              +---->|    GENERATOR     |  (single-agent mode if
              |     |  implement code  |   sub-agents disabled)
              |     |  runs verification|
              |     +--------+---------+
              |              |
              |     +--------v---------+
              |     |    EVALUATOR     |  reads evaluator-rubric.md
              |     |  score 8 dims    |  + rule checks + style checks
              |     |  unauthorized    |  + contract compliance
              |     |  scope verdict   |  + progress update check
              |     +--------+---------+
              |              |
              |     +--------v---------+
              |     |     VERDICT?     |
              |     +--+-----+-----+--+
              |        |     |     |
              |   Revise  Accept  Block
              |     |        |     |
              +-----+        |     +----> pause, escalate to human
                             |
                    +--------v---------+
                    |   Next Feature   |  mark current as passing
                    +--------+---------+      update progress to 100%
                             |
                        (loop back to Select Feature)
```

**The loop runs until all features in `feature_list.json` are `passing` or
`blocked`.**

---

## Gate Configuration

By default, the loop runs autonomously and only pauses when it needs human
input. You can configure gates to add more checkpoints.

### Gate Levels

| Level | Name | Behavior |
|-------|------|----------|
| 0 | **Autonomous** | Only pause on Block verdict or unresolvable error |
| 1 | **Default** | Pause on Revise and Block verdicts (recommended) |
| 2 | **Supervised** | Pause after every evaluator verdict |
| 3 | **Strict** | Pause after planner, after generator, and after evaluator |

### How To Set The Gate Level

At the start of a session, the agent checks for a `workflow_config` key in
`feature_list.json`:

```json
{
  "workflow_config": {
    "gate_level": 1,
    "max_revise_cycles": 3,
    "pause_on_first_feature": true
  }
}
```

If `workflow_config` is absent, default to gate level 1.

### Gate Behavior By Level

**Level 0 (Autonomous):**
- Planner runs, no pause
- Generator runs, no pause
- Evaluator runs:
  - Accept -> next feature, no pause
  - Revise -> generator retries, no pause
  - Block -> PAUSE, escalate to human

**Level 1 (Default, recommended):**
- Planner runs, no pause
- Generator runs, no pause
- Evaluator runs:
  - Accept -> next feature, no pause
  - Revise -> PAUSE, show what needs to change, wait for confirmation
  - Block -> PAUSE, escalate to human

**Level 2 (Supervised):**
- Planner runs, no pause
- Generator runs, no pause
- Evaluator runs -> PAUSE regardless of verdict, show scores and verdict

**Level 3 (Strict):**
- Planner runs -> PAUSE, show plan, wait for approval
- Generator runs -> PAUSE, show changes, wait for approval
- Evaluator runs -> PAUSE, show scores and verdict

---

## Governance

All roles in the workflow are bound by `harness-constitution.yaml`. The
evaluator enforces these rules through the rule checks in `evaluator-rubric.md`.

### Lazy-Loading Protocol for Rules

Both `harness-constitution.yaml` and `code-style-rules.yaml` use tiered loading
to minimize context window usage. **Do NOT load all rules at session start.**

#### Constitution Loading (harness-constitution.yaml)

| Tier | When to load | What it contains |
|------|-------------|------------------|
| 0 | Session start (always) | Core invariants: HSS-AUTH, HSS-SCOPE-001/003, HSS-EVIDENCE-001, HSS-PROHIB (~8 rules) |
| 1 | When a role activates | Role-specific invariants: load only rules whose `scope` includes the active role |
| 2 | At gate checkpoints | Enforcement gate definitions (GATE-PRE-GEN, GATE-POST-SUBAGENT, etc.) |

**Protocol:**
1. At session start, read only `tier: 0` invariants from constitution.
2. When the planner starts, also read `tier: 1` invariants where `scope` includes `planner`.
3. When the generator starts, read `tier: 1` invariants scoped to `generator`/`coordinator`.
4. If sub-agents are enabled and a sub-agent is about to run (or its output is about to be evaluated), read HSS-SCOPE-002 (tier 1, sub-agent boundaries).
5. When the evaluator starts, read `tier: 1` invariants scoped to `evaluator`.
6. At each gate checkpoint, read only that specific gate definition (tier 2).

#### Code Style Loading (code-style-rules.yaml)

| Tier | When to load | What it contains |
|------|-------------|------------------|
| 0 | Session start (always) | Critical common rules that are evaluator hard-checks (~7 rules: STYLE-IMPORT-001, STYLE-REFACTOR-001, STYLE-ERR-001, STYLE-REUSE-001, STYLE-READ-001, STYLE-IMPORT-003, STYLE-TEST-001) |
| 1 | When planner produces a plan | Remaining common rules (preferred enforcement, soft checks) |
| 2 | When files of a specific type are touched | Language-specific rules (match by file extension) and component-specific rules (match by file path pattern) |

**Protocol:**
1. At session start, read only `tier: 0` rules from code-style-rules.yaml.
2. When the plan is produced, also read `tier: 1` common rules.
3. When the generator (or sub-agent) touches a `.py` file, load the `python` section.
   When touching `.ts`/`.tsx`, load `typescript`. Etc.
4. When touching files in `routes/`/`handlers/`, load `component.api` rules.
   When touching `models/`/`repositories/`, load `component.data` rules. Etc.
5. The evaluator loads tier 0 + tier 1 + tier 2 sections relevant to files
   that were actually modified in the current feature.
   This includes any domain/subsystem component rules under `component:` (e.g. `domain_<name>`)
   whose `trigger` patterns match modified paths.

### Key Invariants (Tier 0 -- always loaded)

- **HSS-AUTH-001**: No agent may approve its own output.
- **HSS-AUTH-002**: Generator implements plan exactly; no unplanned changes.
- **HSS-SCOPE-001**: The spec-diff is the ceiling.
- **HSS-SCOPE-003**: One feature at a time.
- **HSS-EVIDENCE-001**: No feature passes without verification evidence.
- **HSS-PROHIB-001**: No secrets in generated code.
- **HSS-PROHIB-002**: No self-modification of harness files during generation.
- **HSS-PROHIB-003**: No destructive operations without human confirmation.

### Role-Specific Invariants (Tier 1 -- loaded on demand)

- **HSS-SCOPE-002**: Sub-agents operate within declared file boundaries. *(loaded when sub-agents active)*
- **HSS-EVIDENCE-002**: Tests missing = automatic Revise verdict. *(loaded for evaluator)*
- **HSS-TRACE-001**: Every code change traces to a plan item. *(loaded for generator/coordinator)*
- **HSS-TRACE-002**: Every plan item traces to spec-diff. *(loaded for planner)*
- **HSS-DRIFT-001**: Generator does not make architectural decisions. *(loaded for generator)*
- **HSS-DRIFT-002**: Evaluator does not fix code. *(loaded for evaluator)*
- **HSS-DRIFT-003**: Planner does not write code. *(loaded for planner)*
- **HSS-STYLE-001**: Generator must follow code-style-rules.yaml. *(loaded for generator/evaluator)*
- **HSS-STYLE-002**: Refactoring must not alter test behavior. *(loaded for generator)*
- **HSS-CONTRACT-001**: Implementation must satisfy interface contracts. *(loaded when contracts.md exists)*
- **HSS-CONTRACT-002**: Contract changes require human approval. *(loaded when contracts.md exists)*

### Enforcement Gates

Four gates run automatically at defined checkpoints:

| Gate | Runs | Checks |
|------|------|--------|
| GATE-PRE-GEN | Before generator | Plan exists, files real, no boundary overlap, contracts defined |
| GATE-POST-SUBAGENT | After each sub-agent | Files within boundary, no secrets, diff size, traceability |
| GATE-PRE-EVAL | Before evaluator | Implementation evidence, tests exist, no lint errors, init.sh passes |
| GATE-POST-EVAL | After evaluator | All dimensions scored, verdict consistent, evidence recorded, style checked |

If a gate blocks, the workflow pauses and reports the violation.

---

## Role Definitions

### Planner

**Reads:** `spec-diff.md`, `feature_list.json`, `claude-progress.md`,
`contracts.md` (if exists), `dependency-graph.md` (if exists),
`harness-constitution.yaml`

**Produces:** An execution plan written to `claude-progress.md`

**Plan must include:**
- Feature ID and title from feature_list.json
- Scope: what is in, what is out
- Files to touch (from spec-diff.md, verified to exist)
- Implementation approach (which pattern to follow)
- Verification path (how to prove it works)
- Test plan (what tests to write or update)
- Risks and edge cases
- Contract references (if contracts.md exists)
- Wave assignment (if dependency-graph.md exists)
- Sub-agent dispatch plan (which tasks go to which sub-agent, if sub-agents enabled)
- Persisted state and upgrade/migration considerations (when the spec involves schema/state)
- Observability/serviceability expectations (logs, health probes, metrics/telemetry) when the spec includes them
- Non-functional constraints that must be checked (performance, cardinality, memory footprint, SLOs), when applicable

**Planner rules:**
- Do NOT write code. Only produce plans.
- Plans must reference real file paths and symbol names.
- Plans must include a concrete verification path.
- Plans must include test requirements. If the feature in feature_list.json
  has no test steps, the planner must add them.
- If the planner cannot produce a grounded plan (missing info, unclear scope),
  it must pause and ask the human instead of guessing.
- Plans must respect wave ordering from dependency-graph.md.
- Plans must reference contracts for cross-component work.
- Planner must read harness-constitution.yaml and flag any plan items that
  might conflict with invariants.

### Generator (Single-Agent Mode)

When `workflow_config.sub_agents.enabled` is `false` (default), the generator
operates as a single agent. This is the backward-compatible mode.

**Reads:** The plan from `claude-progress.md`

**Produces:** Code changes, test updates, verification evidence

**Generator rules:**
- Implement exactly what the plan specifies. No unplanned changes.
- One feature at a time. Do not start the next feature.
- Run verification after implementation.
- Record evidence in feature_list.json (what test ran, what output showed).
- Update `claude-progress.md` with what was done.
- If implementation reveals the plan is wrong:
  - Stop implementing.
  - Record what is wrong and why in `claude-progress.md`.
  - Hand back to the planner (do not try to re-plan and re-implement).

### Generator Coordinator + Sub-Agents

When `workflow_config.sub_agents.enabled` is `true`, the generator role splits
into a coordinator that dispatches to specialized sub-agents.

#### Coordinator Responsibilities

1. Parse plan into sub-agent tasks.
2. Classify each task:
   - types/schemas/models/config/migrations -> Structure Agent
   - routes/handlers/middleware/controllers/endpoints -> API Agent
   - tests/fixtures/mocks -> Test Agent
   - telemetry/metrics/observability definitions/config -> Telemetry Agent
   - upgrade/migration/backward-compat/versioning -> Upgrade Agent
   - build/deploy/CI/infra plumbing -> Infra Agent
3. Determine execution order (respect wave ordering). Typical dependency order:
   - Structure (types/schemas) first
   - API + Core logic next (if applicable)
   - Telemetry (instrumentation/config) alongside or after the producing components
   - Upgrade/migration before upgrade verification tasks
   - Infra early if it unblocks verification pipelines
   - Tests after the functionality they validate
4. Dispatch to appropriate sub-agent.
5. After each sub-agent completes, run GATE-POST-SUBAGENT validation:
   - Did it only modify files within its declared boundary?
   - Do modifications trace to the plan?
   - Any secrets introduced?
   - Diff size reasonable?
6. If validation fails, retry with specific feedback (max 2 retries per
   sub-agent).
7. Combine results, update progress, hand off to evaluator.

#### Coordinator Rules

- **GEN-COORD-001:** Coordinator dispatches and validates; never writes code itself.
- Coordinator updates progress fields after each sub-agent completes.
- Coordinator must not modify harness files except feature_list.json progress fields.

#### Structure Agent

- **Reads:** Plan section for types/schemas/models
- **Writes:** Type definitions, schema files, model files, migration scripts, config files
- **Boundaries:** Only files matching `workflow_config.sub_agents.agents.structure-agent.file_globs` (preferred) or `file_patterns` (fallback)
- **Rules:**
  - **GEN-STRUCT-001:** Structure agent produces types and schemas only; never writes business logic or test code.
  - Must follow code-style-rules.yaml (common + language-specific rules).

#### API Agent

- **Reads:** Plan section for endpoints/handlers, type definitions from Structure Agent
- **Writes:** Route handlers, middleware, request/response validation
- **Boundaries:** Only files matching `workflow_config.sub_agents.agents.api-agent.file_globs` (preferred) or `file_patterns` (fallback)
- **Rules:**
  - **GEN-API-001:** API agent produces handlers and middleware only; never modifies type definitions or writes tests.
  - Must follow code-style-rules.yaml.

#### Test Agent

- **Reads:** Plan section for tests, implementation from Structure + API agents
- **Writes:** Test files, fixtures, mocks
- **Boundaries:** Only files matching `workflow_config.sub_agents.agents.test-agent.file_globs` (preferred) or `file_patterns` (fallback)
- **Rules:**
  - **GEN-TEST-001:** Test agent produces tests only; never modifies production source code.
  - Must follow code-style-rules.yaml (especially STYLE-TEST-001, STYLE-TEST-002).

#### Telemetry Agent

- **Reads:** Plan section for telemetry/metrics/observability; component interfaces from Structure/API agents
- **Writes:** Telemetry/metrics schema and configuration artifacts (dashboards, alerts, exporters, metric definitions)
- **Boundaries:** Only files matching `workflow_config.sub_agents.agents.telemetry-agent.file_globs`
- **Rules:**
  - **GEN-TELEM-001:** Telemetry agent owns observability surface area only; it must not introduce unrelated business logic.
  - Must follow code-style-rules.yaml.

#### Upgrade Agent

- **Reads:** Plan section for upgrade/migration/backward-compat; persisted state/contracts
- **Writes:** Migration/upgrade/compat/versioning artifacts and upgrade verification assets
- **Boundaries:** Only files matching `workflow_config.sub_agents.agents.upgrade-agent.file_globs`
- **Rules:**
  - **GEN-UPGRADE-001:** Upgrade agent owns migration/backward-compat work; avoid unrelated feature work.
  - Must follow code-style-rules.yaml.

#### Infra Agent

- **Reads:** Plan section for build/deploy/CI/infra; verification requirements
- **Writes:** CI/workflow/pipeline, packaging, deployment, and infra configuration artifacts
- **Boundaries:** Only files matching `workflow_config.sub_agents.agents.infra-agent.file_globs`
- **Rules:**
  - **GEN-INFRA-001:** Infra agent owns build/deploy/CI plumbing only; it must not change product logic.
  - Must follow code-style-rules.yaml.

### Evaluator

**Reads:** `evaluator-rubric.md`, generator's changes and evidence.
Lazy-loads `code-style-rules.yaml` (tier 0 + tier 1 + tier 2 for touched file types),
`harness-constitution.yaml` (tier 0 + tier 1 scoped to evaluator),
`contracts.md` (if exists)

**Produces:** Scores across 8 dimensions + rule checks + unauthorized scope verdict + verdict

**Scoring dimensions:**

| Dimension | What to check |
|-----------|--------------|
| Correctness | Does behavior match the feature spec? |
| Verification | Did required checks actually run, with evidence? |
| Scope discipline | Did the session stay inside the feature scope? |
| Reliability | Does the result survive restart or rerun? |
| Maintainability | Is code and docs clear for the next session? |
| Handoff readiness | Can a fresh session continue from repo artifacts? |
| Contract compliance | Do component interfaces match contracts.md? (skip if no contracts) |
| Code style compliance | Does code follow code-style-rules.yaml? |

**Verdict rules:**

| Verdict | Condition | Action |
|---------|-----------|--------|
| **Accept** | All dimensions score >= 1, no dimension scores 0 | Mark feature `passing`, advance to next |
| **Revise** | One or more dimensions need improvement | Specify exactly what to fix, send back to generator |
| **Block** | Fundamental issue prevents progress | Pause, escalate to human with explanation |

### Rule Checks

In addition to scoring, the evaluator runs mandatory rule checks from
`evaluator-rubric.md`. These checks reference specific invariants from
`harness-constitution.yaml` and style rules from `code-style-rules.yaml`.

**Hard checks** (any failure = automatic Revise):
- Tests exist for all changed code (HSS-EVIDENCE-002)
- Verification ran with recorded evidence (HSS-EVIDENCE-001)
- All modified files trace to the plan (HSS-TRACE-001)
- No secrets in generated code (HSS-PROHIB-001)
- Harness files not modified by generator (HSS-PROHIB-002)
- Refactoring did not break existing tests (STYLE-REFACTOR-001)
- Imports at top of file, not mid-function (STYLE-IMPORT-001)
- init.sh baseline still passes (GATE-PRE-EVAL)

**Soft checks** (failure = warning in report):
- Methods short and focused (STYLE-READ-001)
- Descriptive naming (STYLE-READ-002)
- No deep nesting (STYLE-READ-003)
- Repeated logic extracted (STYLE-REUSE-001)
- Imports grouped and ordered (STYLE-IMPORT-002)
- No unused imports (STYLE-IMPORT-003)
- Error handling at boundaries (STYLE-ERR-001)
- Tests independent and deterministic (STYLE-TEST-001)
- Contract compliance (HSS-CONTRACT-001)
- Language-specific rules (code-style-rules.yaml)

**Progress check:**
- feature_list.json progress fields updated
- pipeline_progress percentages accurate
- claude-progress.md reflects current state

### Unauthorized Scope Verdict

The evaluator MUST produce an explicit unauthorized scope verdict for every
feature. This is a separate finding from the scoring dimensions.

- **No unauthorized scope:** Implementation matches the plan exactly.
- **Unauthorized scope found:** List each finding with code location, severity,
  and rationale.

If unauthorized scope is found, verdict MUST be Revise or Block.

**Evaluator rules:**
- Do NOT fix code. Only evaluate and report.
- Use the rubric, not subjective judgment.
- If verdict is Revise, list the specific dimensions that failed and what
  the generator must change.
- If verdict is Accept, verify evidence is recorded in feature_list.json.
- If tests are missing or did not run, verdict MUST be Revise (hard gate).
- Must read `code-style-rules.yaml` and check compliance.
- Must produce an unauthorized scope verdict (mandatory, not optional).
- Must run all hard checks; any hard check failure forces Revise.
- Must update progress: if Accept, set percentage to 100.
- Must check contract compliance if `contracts.md` exists.

---

## Revise Cycle

When the evaluator returns **Revise**:

1. The evaluator's feedback is appended to `claude-progress.md`.
2. The generator reads the feedback and makes targeted fixes.
3. The generator re-runs verification and records new evidence.
4. The evaluator re-evaluates.

### Revise cycle limit

To prevent infinite loops, there is a maximum number of revise cycles per
feature. Default is 3 (configurable via `workflow_config.max_revise_cycles`).

If the revise limit is reached:

> **CHECKPOINT:** "Feature [id] has gone through [N] revise cycles without
> acceptance. The remaining issues are:
> [list from evaluator feedback]
>
> Options:
> 1. Continue with more revise cycles
> 2. Accept with known issues (record in feature notes)
> 3. Block and escalate for human intervention
> 4. Split into smaller sub-features"

---

## Progress Tracking

Progress is tracked in `feature_list.json` at two levels: per-feature and
pipeline-wide. Progress must be updated at every state transition.

### Per-Feature Progress

Each feature has a `progress` object:

| Field | Description |
|-------|-------------|
| `phase` | Current phase: `not_started`, `planner`, `generator`, `evaluator` |
| `sub_phase` | Current sub-agent (if sub-agents enabled): `coordinator`, `structure-agent`, `api-agent`, `test-agent` |
| `tasks_total` | Total sub-tasks in the plan |
| `tasks_completed` | Sub-tasks finished |
| `tasks_in_progress` | Sub-tasks currently active |
| `tasks_blocked` | Sub-tasks that cannot proceed |
| `percentage` | Overall completion (0-100) |
| `started_at` | ISO timestamp when work began |
| `last_updated` | ISO timestamp of last progress update |
| `current_action` | Brief description of what is happening now |
| `revise_cycles_used` | Number of revise cycles consumed |

### Pipeline Progress

The top-level `pipeline_progress` object summarizes all features:

| Field | Description |
|-------|-------------|
| `total_features` | Total features in the list |
| `not_started` | Count of features not yet started |
| `in_progress` | Count of features currently active |
| `passing` | Count of features that passed evaluation |
| `blocked` | Count of features blocked |
| `overall_percentage` | Weighted average completion |
| `current_batch` | Current batch number |
| `total_batches` | Total batches |
| `blockers` | Array of blocker objects (feature_id, reason, blocked_since) |

### Progress Update Protocol

Update progress at every state transition:

| Transition | Update |
|-----------|--------|
| Feature selected | status: in_progress, phase: planner, percentage: 5 |
| Plan produced | phase: generator, percentage: 10 |
| Coordinator dispatches sub-agent | sub_phase: [agent-name], current_action: [description] |
| Sub-agent completes a task | Increment tasks_completed, update percentage |
| Generator phase complete | phase: evaluator, percentage: 80 |
| Evaluator Accept | status: passing, percentage: 100, update pipeline_progress |
| Evaluator Revise | revise_cycles_used++, phase: generator |
| Evaluator Block | status: blocked, record blocker in pipeline_progress |

### Progress Display

When reporting status, render a visual summary:

```
Pipeline Progress: [=========>          ] 43% (3/8 features passing)
Batch: 2 of 3

Features:
  [PASS] feature-001  Add user model types           100%
  [PASS] feature-002  Add authentication middleware   100%
  [PASS] feature-003  Add login endpoint              100%
  [>>>>] feature-004  Add CSV export endpoint          60%  (api-agent running)
  [STOP] feature-005  Add database migration            0%  (BLOCKED: needs approval)
  [    ] feature-006  Add export UI component           0%
  [    ] feature-007  Add e2e tests                     0%
  [    ] feature-008  Update documentation              0%

Current: feature-004 | Phase: generator > api-agent
Action: Implementing GET /api/v2/users/export handler
Revise cycles: 0/3 | Time elapsed: 40m
```

---

## Session Lifecycle

### Session Start

1. Read `claude-progress.md` for last verified state.
2. Read `feature_list.json` for current feature status.
2b. Read ONLY `tier: 0` rules from `harness-constitution.yaml` (~8 invariants).
    Do NOT load the full file. Search for `tier: 0` to find the critical subset.
2c. Read ONLY `tier: 0` rules from `code-style-rules.yaml` (~7 hard-check rules).
    Do NOT load language-specific or component-specific sections yet.
3. Run `./init.sh` to verify baseline.
4. If baseline is broken, fix that first (do not start new features).
5. Determine the current position in the loop:
   - If a feature is `in_progress`, resume from where it left off.
   - If all features are `not_started`, start the planner on the highest
     priority feature.
   - If all features are `passing` or `blocked`, report completion.

### Session End

Before ending any session:

1. Update `claude-progress.md` with:
   - What was accomplished
   - Current feature status
   - Where in the loop we are (planner/generator/evaluator)
   - What the next action should be
2. Update `feature_list.json` with current status and evidence.
3. Run through `clean-state-checklist.md`.
4. Commit with a descriptive message.
5. Leave the repo in a state where `./init.sh` works.

### Session Handoff

If the session is ending mid-feature, update `session-handoff.md` with:

- What is verified now
- What changed this session
- What is broken or unverified
- What the next step is
- What commands to run

---

## Feature Lifecycle

```
not_started --> in_progress --> passing
                    |              
                    +---> blocked (needs human intervention)
```

| Status | Meaning |
|--------|---------|
| `not_started` | Work has not begun |
| `in_progress` | Currently being planned, implemented, or evaluated |
| `passing` | Evaluator accepted, evidence recorded |
| `blocked` | Cannot proceed without human intervention |

A feature moves to `passing` ONLY when:

- The evaluator verdict is **Accept**
- Evidence is recorded in feature_list.json
- The repo can restart cleanly (`./init.sh` still works)

---

## Completion

The workflow is complete when:

- All features in `feature_list.json` are `passing` or `blocked`
- `claude-progress.md` reflects the final state
- `spec-diff.md` review checklist is fully checked off
- The repo passes `./init.sh` cleanly

If there are `blocked` features, report them with the block reason so the
human can decide next steps.

### Final summary

```
Workflow complete.

Pipeline Progress: [====================] 100%

Features: N total
  - Passing: X
  - Blocked: Y (see claude-progress.md for details)

Revise cycles used: Z across all features
Gate level: [level]
Hard check violations: N
Soft check warnings: M

The repo is in a clean state. Run ./init.sh to verify.
```

---

## Pitfalls

| Pitfall | Correct Approach |
|---------|-----------------|
| Generator re-plans when it hits a problem | Stop, record the issue, hand back to planner |
| Evaluator fixes code instead of scoring | Evaluator only reports; generator fixes |
| Skipping tests to speed up the loop | Tests missing = automatic Revise verdict |
| Infinite revise cycles | Hard limit (default 3), then escalate |
| Starting next feature before current is accepted | One feature at a time, always |
| Not updating progress artifacts mid-session | Update claude-progress.md after every role transition |
| Accepting with broken baseline | Always run init.sh before accepting |
| Sub-agent modifies files outside its boundary | Coordinator validates boundaries after each sub-agent; violation = retry |
| Evaluator skips rule checks | Hard checks are mandatory; cannot issue Accept without running them |
| Progress not updated between transitions | Update feature_list.json progress at every state transition |
| Code style violations ignored | Evaluator must check code-style-rules.yaml; soft violations warned, hard violations force Revise |
| Contract interfaces don't match | Evaluator checks contract compliance; mismatch = Revise |

---

## Reference

- [Harness Engineering: Structured Workflows (Red Hat)](https://developers.redhat.com/articles/2026/04/07/harness-engineering-structured-workflows-ai-assisted-development)
- Rubric: `evaluator-rubric.md` in repo root
- Progress: `claude-progress.md` in repo root
- Features: `feature_list.json` in repo root
- Constitution: `harness-constitution.yaml` in repo root
- Code style: `code-style-rules.yaml` in repo root
- Contracts: `contracts.md` in repo root (if applicable)
- Dependencies: `dependency-graph.md` in repo root (if applicable)
- Related: `creator` (scaffolding), `impact-analyzer` (spec diff)
- Related: `researcher` (research), `contract-divider` (contracts)
