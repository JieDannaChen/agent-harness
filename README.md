# Agent Harness

A structured framework for AI-assisted software development. Agent Harness provides a complete pipeline — from vague idea to finished feature — with governance, quality gates, and human review checkpoints at every stage.

## Why Agent Harness?

AI coding agents are powerful but undisciplined. Without structure, they:
- Drift from the plan and add unplanned features
- Skip tests and claim work is done
- Make architectural decisions they shouldn't
- Leave repos in states where the next session can't continue

Agent Harness solves this with a **multi-role, governed pipeline** that constrains AI agents the same way engineering processes constrain human developers.

## The Pipeline

```
  Idea ──► Research ──► Design ──► Impact Analysis ──► Contracts ──► Implementation
            (optional)              (spec diff)         (optional)    (plan/gen/eval loop)
```

Each phase narrows the solution space for the next. Human checkpoints between phases ensure the AI stays on track.

| Phase | Skill | What it does |
|-------|-------|-------------|
| 0 | **Creator** | Scaffold 16 template files into any repo |
| 0.5 | **Researcher** | Research best practices before designing |
| 1 | **Design Generator** | Turn a capability description into an approved design |
| 2 | **Impact Analyzer** | Scan codebase, produce a spec diff grounded in real file paths |
| 2.5 | **Contract Divider** | Extract interface contracts and dependency graph |
| 3 | **Workflow** | Run the planner/generator/evaluator loop |
| — | **Orchestrator** | Route to the right skill based on where you are |

## Key Features

### Governance (harness-constitution.yaml)
Machine-readable invariants that prevent common AI mistakes:
- **No agent may approve its own output** (HSS-AUTH-001)
- **The spec-diff is the ceiling** — no unplanned changes (HSS-SCOPE-001)
- **No feature passes without verification evidence** (HSS-EVIDENCE-001)
- **No secrets in generated code** (HSS-PROHIB-001)

### Multi-Role Contract
Separation of concerns between AI roles:
- **Planner** — produces bounded execution plans, never writes code
- **Generator** — implements exactly what the plan specifies
- **Evaluator** — scores work across 8 dimensions, never fixes code
- **Sub-agents** — optional specialized agents (structure, API, test, telemetry, upgrade, infra)

### Tiered Rule Loading
Both constitution and code style rules use **lazy loading** to minimize context window usage:
- **Tier 0** — critical rules loaded at session start (~8 rules)
- **Tier 1** — role-specific rules loaded on demand
- **Tier 2** — language/component rules loaded only when relevant files are touched

### Progress Tracking
All state lives in repo artifacts (not chat history):
- `feature_list.json` — machine-readable feature tracker with progress fields
- `claude-progress.md` — session log and verified state
- `spec-diff.md` — human-reviewed repository impact map

## Quick Start

### 1. Initialize a repo

```bash
# Clone agent-harness
git clone https://github.com/JieDannaChen/agent-harness.git

# Initialize harness in your project
python skills/creator/scripts/init_harness.py /path/to/your/project

# Or with uv (recommended)
uv run skills/creator/scripts/init_harness.py /path/to/your/project
```

This copies 16 template files into your project root.

### 2. Customize for your project

Edit these files in your project:
- `init.sh` — set your install/test/start commands
- `AGENTS.md` — describe your project architecture
- `CLAUDE.md` — add your build commands and key paths

### 3. Start working

Use the skills as prompts for your AI coding agent (Claude, GPT, Copilot, etc.):

1. **Fill in** `change-request.md` with what you want to build
2. **Run** the Impact Analyzer skill to produce `spec-diff.md`
3. **Review** the spec diff (human checkpoint)
4. **Run** the Workflow skill to implement features

### Using with openskills

If you use [openskills](https://github.com/numman-ali/openskills), install directly:

```bash
npx openskills install https://github.com/JieDannaChen/agent-harness.git
```

## Project Structure

```
agent-harness/
├── README.md
├── LICENSE
├── skills/
│   ├── orchestrator/          # Entry point — routes to the right skill
│   │   ├── SKILL.md
│   │   └── flow-guide.md      # End-to-end process map with diagrams
│   ├── creator/               # One-time repo scaffolding
│   │   ├── SKILL.md
│   │   ├── scripts/
│   │   │   └── init_harness.py
│   │   └── templates/         # 16 template files
│   │       ├── AGENTS.md
│   │       ├── CLAUDE.md
│   │       ├── feature_list.json
│   │       ├── harness-constitution.yaml
│   │       ├── code-style-rules.yaml
│   │       ├── evaluator-rubric.md
│   │       ├── contracts.md
│   │       ├── dependency-graph.md
│   │       ├── spec-diff.md
│   │       ├── task-template.md
│   │       ├── change-request.md
│   │       ├── init.sh
│   │       ├── claude-progress.md
│   │       ├── session-handoff.md
│   │       ├── clean-state-checklist.md
│   │       └── research-brief.md
│   ├── researcher/            # Research best practices before designing
│   │   └── SKILL.md
│   ├── design-generator/      # Turn ideas into approved designs
│   │   └── SKILL.md
│   ├── impact-analyzer/       # Produce codebase-grounded spec diffs
│   │   └── SKILL.md
│   ├── contract-divider/      # Extract interface contracts
│   │   └── SKILL.md
│   └── workflow/              # The planner/generator/evaluator loop
│       └── SKILL.md
└── docs/
    └── architecture.md        # How the skills fit together
```

## Template Files

When you initialize a repo, these files are created:

| File | Purpose |
|------|---------|
| `AGENTS.md` | Root instruction file — startup workflow, architecture, roles, governance |
| `CLAUDE.md` | Claude-specific operating loop and quick reference |
| `feature_list.json` | Machine-readable feature tracker with progress, sub-agent config |
| `harness-constitution.yaml` | Governance invariants (identity, scope, evidence, traceability) |
| `code-style-rules.yaml` | Tiered code style rules (common + language + component) |
| `evaluator-rubric.md` | 8-dimension scoring rubric with hard/soft rule checks |
| `spec-diff.md` | Repository impact map template |
| `contracts.md` | Interface contract template with full behavioral specs |
| `dependency-graph.md` | Task dependency graph and execution waves |
| `task-template.md` | Structured task template for implementation |
| `change-request.md` | Change request input template |
| `init.sh` | Standard startup and verification script |
| `claude-progress.md` | Session progress log |
| `session-handoff.md` | Compact inter-session handoff |
| `clean-state-checklist.md` | Pre-session-end verification checklist |
| `research-brief.md` | Research brief template |

## Examples

### Example 1: Add a REST API endpoint

```
You: "I need a /api/users endpoint with pagination"

1. Fill in change-request.md:
   Capability: User listing API with cursor-based pagination
   Acceptance criteria: GET /api/users?cursor=X&limit=N returns paginated results

2. Invoke design-generator:
   → Produces a design with API contract, error handling, and pagination strategy
   → You review and approve

3. Invoke impact-analyzer:
   → Scans your codebase, finds existing route files, models, middleware
   → Produces spec-diff.md listing exact files to create/modify
   → You review: "Yes, these 4 files are correct"

4. Invoke workflow:
   → Planner breaks it into 3 tasks (route, service, tests)
   → Generator implements each task
   → Evaluator scores each across 8 dimensions
   → Only passes if tests exist and run green
```

### Example 2: Refactor a module with cross-cutting concerns

```
You: "Refactor the auth module — extract token validation into middleware"

1. Invoke researcher (optional):
   → Surveys best practices for auth middleware patterns
   → Produces research-brief.md

2. Invoke design-generator (with research brief):
   → Design grounded in researched patterns

3. Invoke impact-analyzer:
   → Finds all files importing auth functions
   → Spec diff shows exactly what moves where

4. Invoke contract-divider (for large refactors):
   → Extracts interface contracts between auth middleware and consumers
   → Produces dependency-graph.md with execution waves

5. Invoke workflow:
   → Implements in dependency order (wave 1 → wave 2 → ...)
   → Each wave is independently verifiable
```

### Example 3: Use with Claude Code / Windsurf / Cursor

After initializing your project with the harness templates, simply reference the skills in your AI IDE:

```
Prompt: "Follow the orchestrator skill in skills/orchestrator/SKILL.md
         to help me add dark mode support to my app"

The orchestrator will:
→ Check your harness state (feature_list.json, spec-diff.md)
→ Route you to the correct phase
→ Guide you through the full pipeline
```

## Principles

1. **Constrain before you code.** Each phase narrows the solution space for the next.
2. **Human checkpoints between phases.** Design is approved before impact analysis. Spec diff is approved before implementation.
3. **Ground everything in real code.** File paths and symbol names come from actual codebase analysis, not guesses.
4. **One feature at a time.** Finish it or block it before starting the next.
5. **Evidence over confidence.** A feature is done when verification ran and evidence is recorded, not when the agent says it's done.
6. **The repo is the system of record.** All state lives in repo files, not chat history.
7. **Govern before you generate.** All agents are bound by the constitution. The evaluator enforces it.

## References

- [Harness Engineering: Structured Workflows for AI-Assisted Development (Red Hat)](https://developers.redhat.com/articles/2026/04/07/harness-engineering-structured-workflows-ai-assisted-development)
- [Learn Harness Engineering](https://github.com/learn-harness-engineering) — Templates and course material
- [Agent Skills Specification](https://agentskills.io/home)
- [openskills](https://github.com/numman-ali/openskills) — Skill distribution and installation

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT — see [LICENSE](LICENSE) for details.
