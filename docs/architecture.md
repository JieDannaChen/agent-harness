# Architecture

## How the Skills Fit Together

Agent Harness is a pipeline of 7 skills that progressively constrain the
solution space from a vague idea to verified, production-ready code.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         ORCHESTRATOR                                    │
│  Determines where you are in the process and routes to the right skill  │
└────────┬──────────┬──────────┬──────────┬──────────┬──────────┬────────┘
         │          │          │          │          │          │
         v          v          v          v          v          v
    ┌─────────┐ ┌──────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
    │ Creator │ │Researcher│ │ Design │ │Impact  │ │Contract│ │Workflow│
    │         │ │          │ │  Gen   │ │Analyzer│ │Divider │ │        │
    │Phase 0  │ │Phase 0.5 │ │Phase 1 │ │Phase 2 │ │Phase2.5│ │Phase 3 │
    └─────────┘ └──────────┘ └────────┘ └────────┘ └────────┘ └────────┘
    scaffolds   researches   turns idea  scans code  extracts   runs the
    templates   options      into design into spec   contracts  plan/gen/
    into repo   before       via user    diff with   and dep    eval loop
                designing    feedback    real paths  graph
```

## Skill Details

### Orchestrator (`skills/orchestrator/`)

The front door. When invoked, it:
1. Checks if the repo has harness files
2. Asks what the user has (idea, design, spec diff, resuming)
3. Routes to the correct skill
4. Handles transitions between skills

Also provides status checks at any point in the process.

### Creator (`skills/creator/`)

One-time bootstrapper. Copies 16 template files into a target repo and
customizes them based on the project's language, framework, and structure.

**Input:** target repo path
**Output:** 16 template files in repo root

### Researcher (`skills/researcher/`)

Optional research phase. When the user doesn't know the best approach:
1. Categorizes the problem space
2. Surveys the codebase for existing patterns
3. Researches industry standard approaches
4. Evaluates options against codebase fit
5. Produces a research brief with recommendation

**Input:** problem statement
**Output:** `research-brief.md` (user-approved)

### Design Generator (`skills/design-generator/`)

Turns a capability description (or research brief) into an approved design:
1. Scans codebase and reads existing architecture
2. Drafts a design proposal
3. User reviews and gives feedback
4. Refines until approved

**Input:** capability description or research brief
**Output:** approved design document

### Impact Analyzer (`skills/impact-analyzer/`)

The bridge between "I know what I want" and "I know which files to change":
1. Parses the goal from change-request.md or design doc
2. Scans codebase architecture (real file paths, real symbols)
3. Assesses size and decides batching strategy
4. Produces a spec diff grounded in actual code
5. **Human reviews and approves** (mandatory checkpoint)
6. Generates structured tasks in feature_list.json

**Input:** change-request.md, design doc, or verbal goal
**Output:** approved `spec-diff.md` + populated `feature_list.json`

### Contract Divider (`skills/contract-divider/`)

For medium/large changes with cross-component interfaces:
1. Parses spec-diff into change units
2. Classifies units by type (structure/API/test)
3. Extracts interface contracts between components
4. Builds dependency graph
5. Assigns execution waves
6. **Human reviews and approves** (mandatory checkpoint)

**Input:** approved `spec-diff.md`
**Output:** `contracts.md` + `dependency-graph.md` + updated `feature_list.json`

### Workflow (`skills/workflow/`)

The execution engine. Runs the planner/generator/evaluator loop:

```
Select Feature → Planner → Generator (+ sub-agents) → Evaluator
                                                          │
                                          Accept ← Verdict → Revise
                                            │                   │
                                       Next Feature         Fix & retry
```

**Gate levels** control where the loop pauses for human review (0=autonomous to 3=strict).

**Governance:** All roles are bound by `harness-constitution.yaml`. The evaluator
enforces rules through `evaluator-rubric.md`.

## Governance Architecture

### Constitution (`harness-constitution.yaml`)

Machine-readable invariants organized by concern:

| Concern | Rules | Enforcement |
|---------|-------|-------------|
| Identity & Authority | HSS-AUTH-001, HSS-AUTH-002 | hard-block |
| Scope Fidelity | HSS-SCOPE-001/002/003 | hard-block |
| Evidence & Verification | HSS-EVIDENCE-001/002 | hard-block |
| Traceability | HSS-TRACE-001/002 | hard-block |
| Anti-Drift | HSS-DRIFT-001/002/003 | warn / hard-block |
| Code Style | HSS-STYLE-001/002 | warn / hard-block |
| Prohibited Actions | HSS-PROHIB-001/002/003 | hard-block |
| Contract Compliance | HSS-CONTRACT-001/002 | warn / hard-block |

### Code Style Rules (`code-style-rules.yaml`)

Tiered rule system:
- **Common rules** — readability, reusability, imports, refactoring, error handling, testing
- **Language rules** — Python, JavaScript, TypeScript, Java, Go
- **Component rules** — API, data, UI, domain-specific

### Enforcement Gates

Four gates run automatically at pipeline checkpoints:
1. **GATE-PRE-GEN** — Before generator: plan exists, files real
2. **GATE-POST-SUBAGENT** — After each sub-agent: boundary compliance
3. **GATE-PRE-EVAL** — Before evaluator: implementation evidence exists
4. **GATE-POST-EVAL** — After evaluator: verdict consistent with scores

## Sub-Agent Architecture

When `workflow_config.sub_agents.enabled` is true in `feature_list.json`,
the generator role splits into specialized sub-agents:

| Agent | Scope | File Boundaries |
|-------|-------|-----------------|
| Structure Agent | Types, schemas, models, config, migrations | `**/types/**`, `**/schemas/**`, `**/models/**`, etc. |
| API Agent | Routes, handlers, middleware | `**/routes/**`, `**/handlers/**`, etc. |
| Test Agent | Tests, fixtures, mocks | `**/tests/**`, `**/*.test.*`, etc. |
| Telemetry Agent | Metrics, observability, dashboards | `**/telemetry/**`, `**/metrics/**`, etc. |
| Upgrade Agent | Migrations, backward-compat | `**/migrations/**`, `**/upgrade/**`, etc. |
| Infra Agent | CI/CD, Docker, deployment | `.github/workflows/**`, `Dockerfile*`, etc. |

A **Coordinator** dispatches tasks, validates boundaries, and combines results.
