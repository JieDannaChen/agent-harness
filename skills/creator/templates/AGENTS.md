# AGENTS.md

This repository is designed for long-running coding-agent work. The goal is not
to maximize raw code output. The goal is to leave the repo in a state where the
next session can continue without guessing.

## Startup Workflow

Before writing code:

1. Confirm the working directory with `pwd`.
2. Read `claude-progress.md` for the latest verified state and next step.
3. Read `feature_list.json` and choose the highest-priority unfinished feature.
4. Review recent commits with `git log --oneline -5`.
5. Run `./init.sh`.
6. Run the required smoke or end-to-end verification before starting new work.

If baseline verification is already failing, fix that first. Do not stack new
feature work on top of a broken starting state.

## Repository Overview

<!-- Replace with actual project description -->
- **Project**: [project name]
- **Language**: [primary language]
- **Framework**: [primary framework]
- **Build**: [build command]
- **Test**: [test command]

## Architecture Boundaries

<!-- Replace with actual boundaries -->
- `src/` -- Application source code
- `tests/` -- Test files
- `docs/` -- Documentation

## Working Rules

- Work on one feature at a time.
- Do not mark a feature complete just because code was added.
- Keep changes within the selected feature scope unless a blocker forces a
  narrow supporting fix.
- Do not silently change verification rules during implementation.
- Prefer durable repo artifacts over chat summaries.

## Required Artifacts

- `feature_list.json`: source of truth for feature state and progress
- `claude-progress.md`: session log and current verified status
- `init.sh`: standard startup and verification path
- `session-handoff.md`: optional compact handoff for larger sessions
- `spec-diff.md`: repository impact map (reviewed by human before coding)
- `harness-constitution.yaml`: machine-readable governance invariants
- `code-style-rules.yaml`: common and language-specific code style rules
- `contracts.md`: interface contracts between components (if applicable)
- `dependency-graph.md`: task dependency graph and execution waves (if applicable)

## Roles

This repo uses a multi-role contract governed by `harness-constitution.yaml`:

- **Planner**: reads spec-diff + feature list + contracts, produces bounded
  execution plans. Does not write code. (HSS-DRIFT-003)
- **Generator Coordinator**: reads plan, dispatches tasks to sub-agents,
  validates sub-agent output, combines results. Does not write code directly.
  (HSS-AUTH-002, GEN-COORD-001)
- **Structure Agent**: implements types, schemas, models, config, migrations.
  Writes only within its declared file boundaries. (HSS-SCOPE-002)
- **API Agent**: implements routes, handlers, middleware, validation.
  Writes only within its declared file boundaries. (HSS-SCOPE-002)
- **Test Agent**: implements tests, fixtures, mocks. Writes only test files.
  Never modifies production source code. (HSS-SCOPE-002)
- **Evaluator**: reviews work against `evaluator-rubric.md`, scores across
  8 dimensions, runs hard and soft rule checks, produces unauthorized scope
  verdict, produces Accept / Revise / Block verdict. Does not fix code.
  (HSS-DRIFT-002)

Sub-agent activation is controlled by `workflow_config.sub_agents.enabled` in
`feature_list.json`. When disabled, the Generator role operates as a single
agent (backward compatible with the three-role contract).

## Governance & Lazy Loading

Both `harness-constitution.yaml` and `code-style-rules.yaml` use **tiered loading**
to minimize context window usage. Do NOT read entire files at session start.

### Constitution (harness-constitution.yaml)

- **Tier 0 (always, session start):** ~8 core invariants (HSS-AUTH, HSS-SCOPE-001/003,
  HSS-EVIDENCE-001, HSS-PROHIB). Search for `tier: 0` in the file.
- **Tier 1 (on demand):** Role-specific invariants. Load when a role activates.
  Search for `tier: 1` and filter by `scope` matching the active role.
- **Tier 2 (at gate checkpoints):** Enforcement gate definitions. Load only the
  specific gate when a checkpoint is reached.

Key tier-0 invariants (always in context):

- **HSS-AUTH-001**: No agent may approve its own output.
- **HSS-SCOPE-001**: The spec-diff is the ceiling.
- **HSS-EVIDENCE-001**: No feature passes without verification evidence.
- **HSS-PROHIB-001**: No secrets in generated code.
- **HSS-PROHIB-002**: No self-modification of harness files during generation.

### Code Style (code-style-rules.yaml)

- **Tier 0 (always, session start):** ~7 critical common rules that are evaluator
  hard-checks (STYLE-IMPORT-001, STYLE-REFACTOR-001, STYLE-ERR-001, etc.).
- **Tier 1 (when plan is produced):** Remaining common rules (preferred enforcement).
- **Tier 2 (when specific files are touched):** Language-specific rules loaded by
  file extension (`.py` -> python, `.ts` -> typescript, etc.) and component-specific
  rules loaded by file path pattern (`routes/**` -> api rules, `models/**` -> data rules).

Key tier-0 style rules (always in context):

- Methods should be short, focused, and readable (STYLE-READ-001).
- Extract repeated logic into reusable utilities (STYLE-REUSE-001).
- All imports at the top of the file, never mid-function (STYLE-IMPORT-001).
- Refactoring must not break existing tests (STYLE-REFACTOR-001).

## Definition Of Done

A feature is done only when all of the following are true:

- the target behavior is implemented
- the required verification actually ran
- evidence is recorded in `feature_list.json` or `claude-progress.md`
- the repository remains restartable from the standard startup path
- all hard rule checks in `evaluator-rubric.md` pass
- the unauthorized scope verdict is "no unauthorized scope"
- progress fields in `feature_list.json` show 100% for the feature

## End Of Session

Before ending a session:

1. Update `claude-progress.md`.
2. Update `feature_list.json` (including progress fields and pipeline_progress).
3. Record any unresolved risk or blocker.
4. Commit with a descriptive message once the work is in a safe state.
5. Leave the repo clean enough for the next session to run `./init.sh`
   immediately.
