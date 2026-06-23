# Dependency Graph

<!-- Produced by contract-divider. Shows task execution order. -->

## Task Dependencies

```mermaid
graph TD
    T1[feature-001: description] --> T2[feature-002: description]
    T1 --> T3[feature-003: description]
    T2 --> T4[feature-004: description]
```

<!-- Replace with actual task dependencies from the spec-diff decomposition. -->

## Execution Waves

Tasks are grouped into waves. All tasks in a wave can run in parallel.
A wave starts only after all tasks in the previous wave are complete.

| Wave | Tasks | Depends On | Focus |
|------|-------|-----------|-------|
| 1 | <!-- feature IDs --> | none | Foundation (types, interfaces) |
| 2 | <!-- feature IDs --> | wave 1 | Core (services, logic) |
| 3 | <!-- feature IDs --> | wave 2 | Integration (routes, handlers) |
| 4 | <!-- feature IDs --> | wave 3 | Tests and polish |

## Contracts Required Between Waves

| From (provider) | To (consumer) | Interface |
|-----------------|---------------|-----------|
| <!-- wave 1 task --> | <!-- wave 2 task --> | <!-- type or signature --> |

<!-- See contracts.md for full contract definitions. -->
