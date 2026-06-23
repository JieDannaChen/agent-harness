# Evaluator Rubric

Use this rubric after implementation and before final acceptance.
The evaluator role scores work; it does not fix code.

## Rule Loading For Evaluation

Before scoring, the evaluator must load the correct rule subsets:

1. **Always loaded (tier 0):** Core constitution invariants + critical style rules.
   These are already in context from session start.
2. **Evaluator-scoped (tier 1):** Load constitution invariants where `scope`
   includes `evaluator` (HSS-EVIDENCE-002, HSS-DRIFT-002, HSS-STYLE-001,
   HSS-CONTRACT-001). Load remaining common style rules (tier 1).
3. **File-specific (tier 2):** Identify which file extensions were modified in
   this feature. Load only the matching language sections from
   `code-style-rules.yaml` (e.g., if `.py` files were changed, load `python`
   rules; if `.ts` files, load `typescript`). Load component rules if modified
   files match a component trigger pattern (`routes/**` -> `component.api`, etc.).
   Also load any domain/subsystem component rules under `component:` (convention:
   `domain_<name>`) whose `trigger` patterns match modified paths.

Do NOT load language rules for languages not touched in this feature.
Do NOT load component rules for components not in scope.

## Scoring

| Category | Question | Score (0-2) | Notes |
| --- | --- | --- | --- |
| Correctness | Does the implemented behavior match the requested feature? |  |  |
| Verification | Did the required checks actually run, with evidence? |  |  |
| Scope discipline | Did the session stay inside the chosen feature scope? |  |  |
| Reliability | Does the result survive restart or rerun without repair? |  |  |
| Maintainability | Is the code and documentation clear enough for the next session? |  |  |
| Handoff readiness | Can a fresh session continue work from repo artifacts only? |  |  |
| Contract compliance | Do component interfaces match contracts.md? (skip if no contracts) |  |  |
| Code style compliance | Does the code follow code-style-rules.yaml? |  |  |

**Scale:**
- **0** -- Not met. Significant gap or missing entirely.
- **1** -- Partially met. Works but has notable issues.
- **2** -- Fully met. Clean, verified, documented.

## Verdict

Choose one:

- **Accept** -- All categories score 1 or above, no category scores 0.
- **Revise** -- One or more categories need improvement before acceptance.
- **Block** -- Fundamental issue prevents progress; must be resolved first.

## Unauthorized Scope Verdict

Explicitly state one of the following:

- **No unauthorized scope.** Implementation matches the approved spec-diff
  exactly. No functionality was added beyond the plan.
- **Unauthorized scope found.** List each finding:

| Finding | Code Location | Severity | Rationale |
|---------|---------------|----------|-----------|
|  |  |  |  |

If unauthorized scope is found, verdict MUST be **Revise** or **Block**.

## Rule Checks

The evaluator MUST run these checks before issuing a verdict. A failed check
overrides the scoring — even if all scores are >= 1, a failed hard check
forces a Revise or Block verdict.

### Hard Checks (violation = automatic Revise)

| Check | Rule ID | Pass/Fail | Notes |
|-------|---------|-----------|-------|
| Tests exist for all changed code | HSS-EVIDENCE-002 |  |  |
| Verification actually ran with recorded evidence | HSS-EVIDENCE-001 |  |  |
| All modified files trace to the plan | HSS-TRACE-001 |  |  |
| No secrets in generated code | HSS-PROHIB-001 |  |  |
| Harness files not modified by generator | HSS-PROHIB-002 |  |  |
| Refactoring did not break existing tests | HSS-STYLE-002 / STYLE-REFACTOR-001 |  |  |
| Imports are at top of file, not mid-function | STYLE-IMPORT-001 |  |  |
| init.sh baseline still passes | GATE-PRE-EVAL |  |  |

### Soft Checks (violation = warning in report)

| Check | Rule ID | Pass/Fail | Notes |
|-------|---------|-----------|-------|
| Methods are short and focused (< ~40 lines) | STYLE-READ-001 |  |  |
| Descriptive naming for functions and variables | STYLE-READ-002 |  |  |
| No deep nesting (> 3 levels) | STYLE-READ-003 |  |  |
| Repeated logic extracted into reusable utilities | STYLE-REUSE-001 |  |  |
| Imports grouped and ordered consistently | STYLE-IMPORT-002 |  |  |
| No unused imports | STYLE-IMPORT-003 |  |  |
| Error handling at appropriate boundaries | STYLE-ERR-001 |  |  |
| Tests are independent and deterministic | STYLE-TEST-001 |  |  |
| Contract compliance (if contracts.md exists) | HSS-CONTRACT-001 |  |  |
| Language-specific rules followed (tier 2, load for touched languages only) | See code-style-rules.yaml |  |  |
| Component-specific rules followed (tier 2, load for touched components only) | See code-style-rules.yaml |  |  |

### Progress Check

| Check | Pass/Fail | Notes |
|-------|-----------|-------|
| feature_list.json progress fields updated |  |  |
| pipeline_progress percentages accurate |  |  |
| claude-progress.md reflects current state |  |  |

## Required Follow-Up

- Missing evidence:
- Required fixes:
- Style violations to address:
- Next review trigger:

## Contract

The evaluator:
- Reads this rubric and the generator's output.
- Lazy-loads rules: tier-0 style rules (already in context), tier-1 common rules,
  tier-2 language/component rules matching the file extensions and paths touched.
- Lazy-loads constitution: tier-0 invariants (already in context), tier-1
  invariants scoped to evaluator.
- Scores each category independently.
- Runs all hard checks and soft checks.
- Produces the unauthorized scope verdict.
- Does not modify code or tests.
- If verdict is **Revise**, specifies exactly what the generator must change.
- If verdict is **Accept**, confirms evidence is recorded in feature_list.json.
