---
name: orchestrator
description: >
  Entry point for the harness engineering pipeline. Determines where the user
  is in the process, routes to the correct skill, and provides end-to-end
  flow guidance. Start here if you are unsure which harness skill to use.
metadata:
  category: IDE & Skills
---

# orchestrator

The front door for harness engineering. This skill figures out what the user
has, where they are in the process, and routes them to the right skill.

If you are unsure which skill to invoke, start here.

## When To Use

- User says something about setting up a project for AI-assisted development.
- User wants to start a new feature but is unsure where to begin.
- User has a vague idea and needs to turn it into a concrete plan.
- User is resuming work and needs to figure out where they left off.
- User asks "what do I do next?"

## Flow Guide

See `flow-guide.md` in this skill directory for the complete end-to-end
process map with diagrams.

---

## Routing Logic

When invoked, follow this decision tree:

### 1. Does the repo have harness files?

Check for: `AGENTS.md`, `feature_list.json`, `init.sh`, `claude-progress.md`

- **No harness files** -> Invoke `creator` (Phase 0)
- **Has harness files** -> Continue to step 2

### 2. What does the user have?

Ask the user:

> "What are you starting with?
>
> (A) **A vague idea or capability description** -- I know roughly what I want
>     but have not designed it yet.
>
> (B) **A detailed design doc** -- I have a design and need to figure out
>     which files to change.
>
> (C) **An approved spec diff and task list** -- I have a filled-in
>     spec-diff.md and feature_list.json, ready to implement.
>
> (D) **Resuming previous work** -- I was in the middle of something and
>     need to pick up where I left off.
>
> (E) **A vague problem, help me research** -- I do not know the best
>     approach and want to explore options before designing."

### 3. Route based on answer

**(A) Vague idea or capability:**

```
Invoke skill: design-generator
  -> Input: user's capability description
  -> Output: approved design doc
  -> Then: invoke impact-analyzer
```

**(B) Detailed design doc:**

Design input can be a local file path, a shared doc export, or a URL (including internal Confluence).
If the input is a Confluence URL, first snapshot it into a local, reviewable artifact (so downstream
steps work from stable text) and then treat that artifact as the design doc input.

Check if the design is small enough for one batch:

- **Small design** (affects <= 5 files, 1-3 features):
  ```
  Invoke skill: impact-analyzer
    -> Input: design doc path
    -> Output: spec-diff.md + feature_list.json
  ```

- **Large design** (affects > 5 files or > 3 features):
  ```
  Invoke skill: impact-analyzer
    -> Input: design doc path
    -> Mode: batch breakdown
    -> Output: multiple spec diffs, prioritized batch order
  ```

**(C) Ready to implement:**

```
Invoke skill: workflow
  -> Reads: spec-diff.md, feature_list.json
  -> Runs: planner/generator/evaluator loop
```

**(D) Resuming:**

1. Read `claude-progress.md` to find last state.
2. Read `feature_list.json` to find current feature status.
3. Determine position:
   - If mid-feature (status `in_progress`) -> invoke `workflow`
   - If between features (all `not_started`) -> invoke `workflow`
   - If between batches (all `passing` but more batches pending) ->
     invoke `impact-analyzer` for next batch
   - If spec diff is empty -> ask what user wants to work on next

**(E) Vague problem, needs research:**

```
Invoke skill: researcher
  -> Input: user's problem statement
  -> Output: approved research brief
  -> Then: invoke design-generator (with research brief)
  -> Then: invoke impact-analyzer
```

---

## Mid-Process Transitions

The orchestrator also handles transitions between skills:

### After creator completes:

> "Harness scaffolding is in place. What would you like to do?
>
> 1. Describe a capability to design (-> design-generator)
> 2. Point me at an existing design doc (-> impact-analyzer)
> 3. I already have tasks, start coding (-> workflow)"

### After design-generator completes:

> "Design is approved. Proceeding to impact analysis."
>
> Invoke: impact-analyzer with the approved design

### After researcher completes:

> "Research brief approved. Proceeding to design."
>
> Invoke: design-generator with the research brief as input

### After impact-analyzer completes:

> "Spec diff approved, tasks generated. Ready to start implementation."
>
> Invoke: workflow

### After impact-analyzer completes (medium/large):

If the spec-diff affects multiple modules with cross-component interfaces:

> "Spec diff approved. This change has cross-component interfaces.
> Proceeding to contract extraction."
>
> Invoke: contract-divider

### After contract-divider completes:

> "Contracts and dependency graph approved. Ready to start implementation."
>
> Invoke: workflow

### After workflow completes a batch:

If more batches remain:

> "Batch [N] complete. [M] batches remaining.
> Proceeding to impact analysis for the next batch."
>
> Invoke: impact-analyzer for next batch

If all batches complete:

> "All batches complete. Full verification passing.
> The feature is fully implemented."

---

## Status Check

At any point, the user can ask for a status check. The orchestrator reads
repo artifacts and reports:

```
Pipeline Progress: [=========>          ] 43% (3/8 features passing)
Batch: 2 of 3

Project: [name]
Harness: [present / missing]
Governance: [harness-constitution.yaml present / missing]
Code style: [code-style-rules.yaml present / missing]
Contracts: [contracts.md present / not applicable]

Current phase: [scaffolding / research / design / impact analysis / contracts / implementation]
Current batch: [N of M]
Current feature: [id] - [title] - [status] - [percentage]%
Position in loop: [planner / coordinator / structure-agent / api-agent / test-agent / evaluator]
Gate level: [0-3]
Revise cycles: [used/max]
Blockers: [list or none]
Next action: [what to do next]

Features:
  [PASS] feature-001  Feature title              100%
  [>>>>] feature-002  Feature title               60%  (phase info)
  [STOP] feature-003  Feature title                0%  (BLOCKED: reason)
  [    ] feature-004  Feature title                0%
```

The progress data comes from `feature_list.json` (the `pipeline_progress`
object and per-feature `progress` objects).

---

## Pitfalls

| Pitfall | Correct Approach |
|---------|-----------------|
| User jumps straight to coding without a plan | Route through design + impact analysis first |
| User has a huge design and tries to do it all at once | Suggest batch breakdown |
| User is lost mid-process | Read claude-progress.md and feature_list.json to find position |
| Skills invoked out of order | Use the routing logic above to determine the right entry point |
| User needs research before design | Route through researcher first |
| Spec diff has cross-component interfaces but no contracts | Route through contract-divider |

---

## Reference

- Full process map: `flow-guide.md` (in this skill directory)
- Scaffolding: `creator`
- Research: `researcher`
- Design: `design-generator`
- Impact analysis: `impact-analyzer`
- Contract extraction: `contract-divider`
- Implementation: `workflow`
