---
name: creator
description: >
  Initialize a structured AI-agent harness in any repository. Copies template
  files and sets up initial boundaries so the repo is ready for agent-driven
  development. One-time scaffolding -- use impact-analyzer and
  workflow for ongoing work.
metadata:
  category: IDE & Skills
---

# creator

One-time bootstrapper that copies harness templates into a target repository
and customizes them for the project. After this skill runs, the repo is ready
for the `impact-analyzer` (to plan changes) and `workflow`
(to execute the planner/generator/evaluator loop).

## When To Use

- Starting a new project that will use AI coding agents.
- Adding harness structure to an existing repo that has none.
- Resetting a repo whose agent context has drifted or become stale.

## Related Skills

| Skill | Purpose | When to invoke |
|-------|---------|---------------|
| `orchestrator` | Entry point, routing, flow guide | When unsure where to start |
| `creator` | Copy templates, set up boundaries | Once at project start |
| `researcher` | Research best practices and options | When user has no design |
| `design-generator` | Capability -> design | When starting from a vague idea |
| `impact-analyzer` | Design -> spec diff -> tasks | Before each feature batch |
| `contract-divider` | Spec diff -> contracts + dependency graph | After impact analysis |
| `workflow` | Run planner/generator/evaluator loop | Every coding session |

## Workflow Overview

```
Step 0: Repo Analysis      -->  Understand language, framework, structure
    |
Step 1: Copy Templates     -->  Harness files land in repo root
    |
Step 2: Boundary Setup     -->  Customize AGENTS.md, init.sh, feature_list.json
    |
Done: invoke impact-analyzer to plan your first change
```

---

## Step 0: Repo Analysis

**Entry condition:** User provides a target repository path.

**Target state:** `Repo Understood`

### 0a. Scan the target repository

Explore the repository structure to understand:

- Language(s) and framework(s) used
- Build system and package manager
- Test framework and test location
- Entry points and primary modules
- Existing harness files (AGENTS.md, CLAUDE.md, etc.)

### 0b. Detect existing harness

Check for pre-existing files:

```
AGENTS.md, CLAUDE.md, .cursorrules, .github/copilot-instructions.md,
feature_list.json, claude-progress.md, init.sh, spec-diff.md
```

If harness files already exist, ask the user whether to overwrite, merge, or
skip.

> **CHECKPOINT:** "I found the following existing harness files: [list].
> Should I overwrite them, merge with new content, or skip?"

---

## Step 1: Copy Templates

**Entry condition:** Repo is understood and user has confirmed overwrite policy.

**Target state:** `Templates Copied`

### 1a. Copy core harness files

Run the init script to copy templates into the target repo:

```
uv run skills/creator/scripts/init_harness.py <target-repo-path>
```

This copies the following files to the repo root:

| File | Purpose |
|------|---------|
| `AGENTS.md` | Root instruction file and routing layer |
| `CLAUDE.md` | Claude Code-specific variant |
| `feature_list.json` | Machine-readable feature tracker with progress fields |
| `claude-progress.md` | Session progress log |
| `init.sh` | Standard startup and verification script |
| `session-handoff.md` | Inter-session context handoff |
| `clean-state-checklist.md` | Pre-session-end verification |
| `evaluator-rubric.md` | Quality scoring rubric (8 dims + rule checks) |
| `spec-diff.md` | Repository impact map template |
| `task-template.md` | Structured task template |
| `change-request.md` | Change request input for impact analyzer |
| `harness-constitution.yaml` | Machine-readable governance invariants |
| `code-style-rules.yaml` | Common and language-specific code style rules |
| `research-brief.md` | Research brief template (input for design-generator) |
| `contracts.md` | Interface contracts between components |
| `dependency-graph.md` | Task dependency graph and execution waves |

### 1b. Verify files landed

Confirm all template files exist in the target repo root.

---

## Step 2: Boundary Setup

**Entry condition:** Templates are copied.

**Target state:** `Boundaries Configured`

### 2a. Customize init.sh

Based on the repo analysis from Step 0, update `init.sh` with the correct:

- Install command (e.g., `npm install`, `cargo build`, `pip install -e .`)
- Verification command (e.g., `npm test`, `cargo test`, `pytest`)
- Start command (e.g., `npm run dev`, `cargo run`, `python main.py`)

### 2b. Customize AGENTS.md

Update `AGENTS.md` with:

- Repository purpose and scope
- Key directory layout and module boundaries
- Architecture constraints (layer model, dependency rules)
- Non-negotiable conventions (naming, typing, imports)

### 2c. Customize CLAUDE.md

Update `CLAUDE.md` with:

- Build and run commands
- Key file paths
- Architecture rules specific to the project

### 2d. Populate feature_list.json

If the user has a feature list or spec, populate `feature_list.json` with the
initial features. Otherwise, leave the template placeholder and note that
features should be added before the first coding session.

> **CHECKPOINT:** "I've customized the harness files for your repo.
> Please review AGENTS.md and init.sh before proceeding."

---

## What Happens Next

After this skill completes, the repo has all the scaffolding it needs. The next
steps depend on what the user wants to do:

1. **User knows what to change**: Fill in `change-request.md` with the goal,
   then invoke `impact-analyzer` to produce the spec diff.

2. **User has a design doc but not specific changes**: Point the
   `impact-analyzer` at the design doc and let it discover what
   components to change.

3. **User wants to start coding**: Invoke `workflow` to start the
   planner/generator/evaluator loop.

---

## Quick Reference

```
# Initialize harness in a target repo
uv run skills/creator/scripts/init_harness.py /path/to/repo

# Initialize with --force to overwrite existing files
uv run skills/creator/scripts/init_harness.py /path/to/repo --force

# Initialize with only core files (no spec-diff, task-template, etc.)
uv run skills/creator/scripts/init_harness.py /path/to/repo --minimal

# List what would be copied (dry run)
uv run skills/creator/scripts/init_harness.py /path/to/repo --dry-run
```

---

## Pitfalls

| Pitfall | Correct Approach |
|---------|-----------------|
| Running this skill on a repo that already has a mature harness | Check existing files first; use `--force` only if intentional |
| Forgetting to customize init.sh | Always update install/test/start commands for the actual project |
| Leaving feature_list.json with placeholder data | Populate before the first coding session |
| Skipping AGENTS.md customization | Generic instructions lead to generic agent output |

---

## Reference

- [Harness Engineering: Structured Workflows (Red Hat)](https://developers.redhat.com/articles/2026/04/07/harness-engineering-structured-workflows-ai-assisted-development)
- [Learn Harness Engineering](https://github.com/learn-harness-engineering) -- Templates and course material
- Template source: `skills/creator/templates/`
