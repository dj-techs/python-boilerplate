# 1. Record architecture decisions

Date: 2026-04-30
Status: Accepted

## Context

Architectural decisions accumulate. Without a record, future engineers
re-litigate them — sometimes reverting good decisions because nobody
remembers why they were made.

We need a lightweight format for capturing decisions that are:
- Hard to reverse.
- Affect more than one team / module.
- Aren't obvious from reading the code.

## Decision

We use Architecture Decision Records (ADRs) as proposed by Michael
Nygard. ADRs live in `docs/adr/` as numbered Markdown files.

**Format** (this file is the template):

```
# N. <Title>

Date: YYYY-MM-DD
Status: Proposed | Accepted | Deprecated | Superseded by [N](N-...)

## Context
What problem are we solving? What constraints are we working under?

## Decision
What are we doing?

## Consequences
What becomes easier? What becomes harder? What becomes impossible?

## Alternatives considered
Brief — what we evaluated, why we didn't pick it.
```

**Rules:**

- ADRs are **immutable once Accepted**. To change a decision, add a new ADR
  that supersedes the old one.
- File naming: `NNNN-kebab-case-title.md`, NNNN is sequential (zero-padded
  to 4 digits — gives us room to grow).
- Status starts at Proposed in the PR; flips to Accepted on merge.
- One decision per ADR. If you find yourself with multiple, split.

## Consequences

**Easier:**
- Future engineers can see what was tried and why.
- PR review has a vocabulary — "this looks like an ADR" is a useful
  prompt.
- Onboarding has a chronological history of how the codebase got to its
  current shape.

**Harder:**
- One more thing to write when making a non-trivial change. Mitigate by
  keeping ADRs short — most are under 200 words.

**Impossible:**
- Pretending we never made a decision. The record stays.

## Alternatives considered

- **Confluence / wiki.** Decision context drifts away from the code.
  Searching is worse. Linking from PRs is fragile.
- **Git history alone.** Commit messages don't capture *why* at the level
  that matters; rebases and squashes erase intent.
- **No formal record.** Tried it. Didn't work — same arguments resurfaced
  every 6 months.
