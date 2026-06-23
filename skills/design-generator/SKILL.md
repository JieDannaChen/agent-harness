---
name: design-generator
description: >
  Turn a capability description or vague idea into an approved design through
  collaborative iteration. The agent drafts a design grounded in the actual
  codebase, the user gives feedback, the agent refines, and the cycle repeats
  until the user approves. Output is a design doc ready for impact analysis.
metadata:
  category: IDE & Skills
---

# design-generator

Bridges the gap between "I know what I want" and "here is the design."
This skill produces a codebase-grounded design through collaborative iteration
with the user. The agent never decides the design alone -- the user approves
every version.

## When To Use

- User has a vague idea ("I want user authentication").
- User has a capability description but no concrete design.
- User wants to explore design options before committing.
- User has a rough design in their head but needs it written down and
  validated against the actual codebase.
- User already has a detailed design doc (e.g., an architecture spec or design doc)
  and wants it normalized into a codebase-grounded design that is ready for impact analysis.

## Prerequisites

The target repo should have harness scaffolding (AGENTS.md, etc.).
If not, run `creator` first.

## Related Skills

| Skill | Purpose | When to invoke |
|-------|---------|---------------|
| `orchestrator` | Entry point, routing | When unsure where to start |
| `creator` | Scaffolding | Once at project start |
| `researcher` | Research best practices | Before design if user needs research |
| `design-generator` | Capability -> design | Before impact analysis |
| `impact-analyzer` | Design -> spec diff -> tasks | After design is approved |
| `contract-divider` | Spec diff -> contracts + dependency graph | After impact analysis |
| `workflow` | Planner/generator/evaluator loop | After tasks are generated |

## Workflow Overview

```
Input: capability description (verbal, written, or change-request.md)
    |
Step 1: Understand the capability
    |
Step 2: Scan codebase for context
    |
Step 3: Draft design proposal          <--+
    |                                      |
Step 4: Present to user                   |
    |                                      |
Step 5: User feedback                     |
    |                                      |
    +--- satisfied? ---> Step 6: Approve   |
    |                                      |
    +--- not satisfied? --- refine --------+
    |
Step 6: Write approved design doc
    |
Output: design doc ready for impact-analyzer
```

---

## Step 1: Understand The Capability

**Entry condition:** User provides a capability description.

**Target state:** `Capability Understood`

### 1a. Capture the input

Accept the capability description from any source:

- An approved `research-brief.md` (from `researcher`)
- Verbal description in conversation
- `change-request.md` in repo root
- A document or spec the user points to
- A ticket or issue description

If a `research-brief.md` exists, read it first. The research brief provides
pre-evaluated approaches, codebase fit analysis, and a recommendation. Use it
to inform the design proposal instead of re-researching from scratch.

### 1b. Extract key dimensions

From the input, identify (ask the user if unclear):

| Dimension | Question |
|-----------|----------|
| **What** | What should the system do that it cannot do today? |
| **Who** | Who is the user or consumer of this capability? |
| **Why** | What problem does this solve? What pain does it remove? |
| **Scope** | What is explicitly included? What is explicitly excluded? |
| **Quality bar** | What does "good enough" look like? |
| **Constraints** | What must NOT change? What is off-limits? |

### 1c. Design completeness checklist (when input is already a detailed design)

If the input is already a detailed architecture/design spec, ensure the normalized design explicitly covers (or explicitly marks as not applicable):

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

### 1d. Clarify ambiguity

If any dimension is unclear, ask focused questions. Do not guess.

> "Before I explore design options, I want to make sure I understand
> the capability correctly:
>
> - **What:** [restate in one sentence]
> - **Who:** [user/consumer]
> - **Why:** [problem it solves]
> - **Scope:** [in/out]
> - **Constraints:** [limits]
>
> Is this accurate? Anything to add or correct?"

Do not proceed until the user confirms.

---

## Step 2: Scan Codebase For Context

**Entry condition:** Capability is understood and confirmed.

**Target state:** `Context Gathered`

### 2a. Read existing architecture

Scan for and read:

- `AGENTS.md`, `ARCHITECTURE.md` -- project structure and rules
- `docs/design-docs/` -- existing design decisions
- `docs/product-specs/` -- existing product behavior
- `README.md` -- project overview
- Package manifests -- dependencies and frameworks

### 2b. Find related code

Search the codebase for:

- **Similar features** -- how were comparable capabilities implemented?
- **Adjacent modules** -- what modules would this capability interact with?
- **Existing patterns** -- what design patterns does the codebase use?
- **Extension points** -- where is the codebase designed to be extended?
- **Test patterns** -- how are similar features tested?

### 2c. Identify constraints from code

Note hard constraints the codebase imposes:

- Framework-specific patterns that must be followed
- Type system constraints
- Module boundary rules from ARCHITECTURE.md
- Existing abstractions that should be reused (not reinvented)
- Code style rules from `code-style-rules.yaml` (if present)
  - If the repo uses tier-2 component rules under `component:` (including `domain_<name>`), treat these as design-derived invariants.
  - Ensure the design explicitly maps subsystem constraints into:
    1) contracts.md (interface signatures, schemas, invariants, verification), and
    2) component `domain_<name>` rules (lazy-loaded by trigger patterns).
- Governance constraints from `harness-constitution.yaml` (if present)

### 2d. Incorporate research brief (if available)

If a `research-brief.md` exists from a prior `researcher` run:

- Use the recommended approach as the starting point for the design
- Reference the codebase fit analysis to validate the recommendation
- Surface any conflicts between the recommendation and codebase constraints
- Carry forward open questions that the researcher identified

---

## Step 3: Draft Design Proposal

**Entry condition:** Context is gathered from codebase analysis.

**Target state:** `Design Drafted`

### 3a. Produce a design document

If the user provides an existing design doc, first normalize it into the structure below (do not
rewrite the design intent; focus on making it explicit, complete, and traceable to codebase reality).

Write a design doc covering these sections:

```markdown
# Design: [Capability Name]

## Summary
[One paragraph: what this design proposes and why]

## Capability
- **What:** [what the system will do]
- **Who:** [user/consumer]
- **Why:** [problem solved]

## Current State
[What exists in the codebase today that is relevant.
 Reference actual files, modules, patterns.]

## Proposed Approach

### Overview
[High-level description of the approach]

### Components
[For each component affected or added:]

#### [Component Name]
- **Location:** `path/to/module/`
- **Responsibility:** [what it owns]
- **Changes:** [what is new or modified]
- **Interfaces:** [how it connects to other components]
- **Follows pattern from:** `path/to/existing/example`

### Data Flow
[How data moves through the system for this capability.
 Reference actual types and interfaces.]

### Test Strategy
[How this will be tested. Reference existing test patterns.]

## Alternatives Considered
[At least one alternative approach with pros/cons.
 Why the proposed approach was chosen over alternatives.]

## Risks
[What could go wrong. Edge cases. Performance concerns.]

## Out Of Scope
[What this design explicitly does NOT cover.]

## Open Questions
[Anything that needs user decision or further investigation.]

## Size Estimate
- **Files affected:** ~N
- **New files:** ~N
- **Estimated batches:** N (if > 1, suggest batch breakdown)
```

### 3b. Ground every claim

Every file path, module name, type name, and pattern reference in the design
must be verified against the actual codebase. If you reference
`UserService.create()`, confirm it exists. If you say "follow the pattern
in `src/routes/auth.ts`", confirm that file exists and has the pattern.

### 3c. Provide alternatives when design choices are non-obvious

If there are multiple valid approaches, present them with tradeoffs:

```markdown
### Option A: [approach name]
- Pros: [list]
- Cons: [list]
- Best when: [conditions]

### Option B: [approach name]
- Pros: [list]
- Cons: [list]
- Best when: [conditions]

### Recommendation: [which option and why]
```

Let the user decide. Do not assume.

---

## Step 4: Present To User

**Entry condition:** Design is drafted and grounded in codebase.

**Target state:** `Awaiting Feedback`

> **CHECKPOINT:** "Here is a design proposal for [capability name].
>
> **Key decisions for you:**
> - [Decision 1: e.g., which approach to use]
> - [Decision 2: e.g., scope boundary question]
> - [Decision 3: e.g., test coverage level]
>
> **Open questions:**
> - [Question 1]
> - [Question 2]
>
> Please review and let me know:
> 1. Is the overall approach right?
> 2. Should any scope be added or removed?
> 3. Do you have preferences on the open decisions?
> 4. Anything I missed?"

Present the full design doc, then ask for specific feedback.

---

## Step 5: User Feedback And Refinement

**Entry condition:** Design presented, user provides feedback.

**Target state:** `Design Refined` or `Design Approved`

### 5a. Process feedback

For each piece of user feedback:

1. Understand what the user wants changed.
2. Check if the change is consistent with codebase constraints.
3. If the change conflicts with a codebase constraint, explain the conflict
   and propose an alternative.
4. Update the design doc.

### 5b. Re-scan if needed

If user feedback changes the scope or approach significantly, re-scan the
affected parts of the codebase to verify the revised design is still grounded.

### 5c. Present refined version

> "I've updated the design based on your feedback:
>
> **Changes made:**
> - [Change 1]
> - [Change 2]
>
> **Remaining open questions:**
> - [If any]
>
> Does this look right? Ready to approve, or more changes needed?"

### 5d. Iteration limit

There is no hard limit on iterations -- continue until the user is satisfied.
However, if the design has gone through 5+ iterations without convergence,
suggest:

> "We've been through several iterations. To make progress, I suggest we:
> 1. Approve the current version with noted caveats
> 2. Move to impact analysis where we can validate against real code
> 3. Revisit design decisions that surface during implementation
>
> Design does not need to be perfect -- it needs to be good enough to
> constrain the solution space."

---

## Step 6: Approve And Output

**Entry condition:** User approves the design.

**Target state:** `Design Approved`

### 6a. Write the design doc

Save the approved design to:

- `docs/design-docs/[capability-name].md` (if the directory exists)
- Or `design-[capability-name].md` in repo root (if no docs directory)

### 6b. Determine if batch breakdown is needed

Based on the size estimate in the design:

- **Small** (<= 5 files affected, 1-3 features): single spec diff is fine
- **Medium** (6-15 files, 4-8 features): consider 2-3 batches
- **Large** (> 15 files, > 8 features): batch breakdown recommended

If batch breakdown is needed, note it in the design doc and inform the user:

> "This design is large enough that I recommend breaking it into [N] batches
> for implementation. The impact-analyzer will handle the breakdown
> when you invoke it next."

### 6c. Handoff

> "Design approved and saved to [path].
>
> Next step: invoke `impact-analyzer` to produce the spec diff
> and task breakdown from this design.
>
> If the design is large, the analyzer will offer to split it into
> batches (dependency-based or feature-slice)."

---

## Pitfalls

| Pitfall | Correct Approach |
|---------|-----------------|
| Agent decides design without user input | Always present options and let user decide |
| Design references files that do not exist | Verify every path and symbol against the codebase |
| Design is too vague to act on | Include specific file paths, types, and patterns |
| Design is too detailed (implementation-level) | Design describes what and where, not line-by-line how |
| Skipping alternatives when choices exist | Present at least one alternative with tradeoffs |
| Infinite iteration without converging | After 5+ rounds, suggest approving and refining during implementation |

---

## Reference

- Flow guide: `orchestrator/flow-guide.md`
- Prior step (optional): `researcher` (produces research-brief.md)
- Next step after this skill: `impact-analyzer`
- Template input: `change-request.md` or `research-brief.md` in repo root
