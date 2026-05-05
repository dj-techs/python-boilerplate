<!--
Title format: Conventional Commits — `<type>(<scope>): <summary>`
e.g., `feat(users): add email-verified flag`
-->

## Summary
<!-- 1-2 sentences: what changed and why. Link the ticket if there is one. -->

## Changes
<!-- Bullet list of the substantive changes. Skip the trivia (formatting, autogen). -->
-

## Test plan
<!-- How a reviewer can verify this works. Be specific. -->
- [ ] `make format && make lint && make typecheck && make test` passes locally
- [ ]
- [ ]

## Risk & rollback
<!-- One sentence on the blast radius. Migration changes? Schema changes? Config changes that need a deploy ordering? -->
- Risk:
- Rollback:

## Checklist
- [ ] Tests added or updated (unit + at least one integration if applicable)
- [ ] Coverage stays at or above 80%
- [ ] Docs / ADR updated if architecturally significant
- [ ] No secrets, debug code, or commented-out blocks
- [ ] Migrations reviewed for online safety (see `.claude/skills/db-migrations`)
