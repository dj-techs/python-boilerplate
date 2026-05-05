---
description: Propose a refactor PLAN before touching code. Do not edit until the user approves.
allowed-tools: Read, Glob, Grep, Bash(git log:*), Bash(git blame:*)
argument-hint: "<path>"
---

Analyze the code at **${1}** and propose a refactor plan. **Do not edit any files yet.**

### Investigation

1. Read `${1}` in full.
2. Find all call sites: `Grep` for the public symbols defined there.
3. Check `git log -- ${1}` to understand recent churn — frequent changes mean either active development or instability.
4. Check the surrounding tests — do they test behavior or implementation?

### Identify

- **Code smells** — duplicated logic, deep nesting, god functions, primitive obsession, leaky abstractions.
- **Testability blockers** — hidden state, hard-to-mock dependencies, mixed I/O and logic.
- **Performance traps** — N+1 queries, sync I/O in async paths, unbounded loops.
- **Type safety gaps** — `Any`, `# type: ignore`, untyped dicts as records.

### Output

```
## What ${1} does
<1-2 sentences>

## Concerns (ranked by impact × ease)
1. <concern> — <impact> — <fix sketch>
2. ...

## Proposed refactor
<step-by-step, smallest safe diffs first>

## Risk
<what could break, what tests cover it, what doesn't>

## Out of scope
<things tempting to fix but better as a separate PR>
```

Then ask the user: **"Want me to proceed with step 1, all of it, or revise the plan?"**
