# Harness Engineering -- End-to-End Flow Guide

This document maps the full process from a vague idea to a finished feature.
Use it to understand where you are and what to do next.

## The Full Pipeline

```
  +---------------------------------------------------------+
  |  What do you have?                                      |
  |                                                         |
  |  (A) Nothing / vague idea                               |
  |  (B) Capability description                             |
  |  (C) Detailed design doc                                |
  |  (D) Approved spec diff + feature list                  |
  |  (E) Repo with no harness at all                        |
  |  (F) Vague problem, need research                       |
  +-----------+---------------------------------------------+
              |
              v
  +===========================================================+
  | Phase 0: SCAFFOLDING (if repo has no harness)             |
  |                                                           |
  | Skill: creator                             |
  | Input:  target repo path                                  |
  | Output: 16 template files in repo root                    |
  |         customized AGENTS.md, CLAUDE.md, init.sh          |
  |         harness-constitution.yaml, code-style-rules.yaml  |
  |                                                           |
  | Skip if: repo already has AGENTS.md + feature_list.json   |
  +=======================+===================================+
                          |
                          v
  +===========================================================+
  | Phase 0.5: RESEARCH (if starting from vague problem)      |
  |                                                           |
  | Skill: researcher                          |
  | Input:  problem statement                                 |
  | Output: research-brief.md (user-approved)                 |
  |                                                           |
  | How it works:                                             |
  |   1. Categorize the problem space                         |
  |   2. Survey codebase for existing patterns                |
  |   3. Research industry standard approaches                |
  |   4. Evaluate options against codebase fit                |
  |   5. Produce research brief with recommendation           |
  |   6. User reviews and approves                            |
  |                                                           |
  | Skip if: you already have a design or capability desc     |
  +=======================+===================================+
                          |
                          v
  +===========================================================+
  | Phase 1: DESIGN (if starting from idea or capability)     |
  |                                                           |
  | Skill: design-generator                    |
  | Input:  capability description or research brief          |
  | Output: design doc (user-approved)                        |
  |                                                           |
  | How it works:                                             |
  |   1. Agent scans codebase + reads existing architecture   |
  |   2. Agent drafts a design proposal                       |
  |   3. User reviews, gives feedback                         |
  |   4. Agent refines, user reviews again                    |
  |   5. Repeat until user approves                           |
  |                                                           |
  | Skip if: you already have a detailed design doc           |
  +=======================+===================================+
                          |
                          v
  +===========================================================+
  | Phase 2: IMPACT ANALYSIS (design -> spec diff -> tasks)   |
  |                                                           |
  | Skill: impact-analyzer                     |
  | Input:  approved design doc or change-request.md          |
  | Output: spec-diff.md (human-approved)                     |
  |         feature_list.json populated with tasks            |
  |                                                           |
  | For large designs:                                        |
  |   - Choose batching strategy (dependency or feature-slice)|
  |   - Analyzer splits into batches                          |
  |   - Each batch gets its own spec diff                     |
  |   - Human approves batch order                            |
  |                                                           |
  | Skip if: you already have approved spec diff + tasks      |
  +=======================+===================================+
                          |
                          v
  +===========================================================+
  | Phase 2.5: CONTRACT EXTRACTION (if multi-component)       |
  |                                                           |
  | Skill: contract-divider                    |
  | Input:  approved spec-diff.md                             |
  | Output: contracts.md, dependency-graph.md                 |
  |         feature_list.json updated with waves + agents     |
  |                                                           |
  | How it works:                                             |
  |   1. Parse spec-diff into change units                    |
  |   2. Classify units by type (structure/API/test)          |
  |   3. Extract interface contracts                          |
  |   4. Build dependency graph                               |
  |   5. Assign execution waves                               |
  |   6. Human reviews and approves                           |
  |                                                           |
  | Skip if: small change (<=3 files) or no cross-component   |
  |          interfaces                                       |
  +=======================+===================================+
                          |
                          v
  +===========================================================+
  | Phase 3: IMPLEMENTATION (planner/generator/evaluator)     |
  |                                                           |
  | Skill: workflow                            |
  | Input:  spec-diff.md + feature_list.json                  |
  |         + contracts.md + dependency-graph.md (if present)  |
  |         + harness-constitution.yaml + code-style-rules.yaml|
  | Output: implemented features, passing tests, evidence     |
  |                                                           |
  | Loop per feature:                                         |
  |   Planner -> Coordinator -> Sub-Agents -> Evaluator       |
  |   Accept -> next feature                                  |
  |   Revise -> generator fixes, evaluator re-reviews         |
  |   Block  -> escalate to human                             |
  |                                                           |
  | Gate levels: 0 (autonomous) to 3 (strict)                 |
  | Evaluator: 8 dimensions + rule checks + style checks      |
  +=======================+===================================+
                          |
                          v
  +===========================================================+
  | Phase 4: BATCH COMPLETION (if multi-batch)                |
  |                                                           |
  | When current batch is done:                               |
  |   1. Verify all features passing                          |
  |   2. Run full verification (init.sh)                      |
  |   3. Commit and record progress                           |
  |   4. Move to next batch -> back to Phase 2                |
  |                                                           |
  | When all batches done:                                    |
  |   - Final verification                                    |
  |   - Update all progress artifacts                         |
  |   - Report completion with progress summary               |
  +===========================================================+
```

## Quick Decision Matrix

| You have... | Start at... | Invoke... |
|-------------|------------|-----------|
| Nothing, just a vague problem | Phase 0 + Phase 0.5 | `creator` then `researcher` |
| Nothing, just an idea | Phase 0 + Phase 1 | `creator` then `design-generator` |
| A capability description | Phase 1 | `design-generator` |
| A detailed design doc | Phase 2 | `impact-analyzer` |
| An approved spec diff (multi-component) | Phase 2.5 | `contract-divider` |
| An approved spec diff + feature list | Phase 3 | `workflow` |
| A repo with no harness files | Phase 0 | `creator` |
| A mid-session resume | Phase 3 | `workflow` (reads claude-progress.md) |

## Skill Map

```
creator --> researcher --> design-generator --> impact-analyzer --> contract-divider --> workflow
     (scaffolding)           (research)                   (design)                          (spec diff)                       (contracts)                        (plan/gen/eval)
     one-time                optional                     per-capability                     per-feature-batch                 per-feature-batch                  per-session
```

## Key Principles

1. **Constrain before you code.** Every phase narrows the solution space for
   the next phase. Design constrains impact analysis. Impact analysis constrains
   implementation. Implementation constrains evaluation.

2. **Human checkpoints between phases.** The user approves the design before
   impact analysis. The user approves the spec diff before implementation. The
   evaluator verdict is the checkpoint within implementation.

3. **Ground everything in real code.** File paths, symbol names, and patterns
   must come from actual codebase analysis, not guesses.

4. **One feature at a time.** Within the implementation loop, only one feature
   is active. Finish it or block it before starting the next.

5. **Evidence over confidence.** A feature is done when verification ran and
   evidence is recorded, not when the agent says it is done.

6. **The repo is the system of record.** All state lives in repo files
   (claude-progress.md, feature_list.json, spec-diff.md). Not in chat history.

7. **Govern before you generate.** All agents are bound by
   harness-constitution.yaml. Code style is enforced by code-style-rules.yaml.
   The evaluator checks both. Rules prevent drift, scope creep, and quality
   erosion.
