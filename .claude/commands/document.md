---
description: Generate or update docstrings and propose an ADR when the change is architectural.
allowed-tools: Read, Edit, Write, Glob, Grep
argument-hint: "<path>"
---

Improve documentation for **${1}**.

### What to do

1. **Read** `${1}` in full.
2. **Public API** (anything not prefixed with `_`): add or update a Google-style docstring with:
   - One-line summary.
   - `Args:`, `Returns:`, `Raises:` — only the sections that apply.
   - A `Example:` block when the call shape is non-obvious.
3. **Private helpers** (`_foo`): only add a one-line comment if the *why* is non-obvious. Default to no comment.
4. **Module docstring**: if missing, add one — what this module is for, what it should *not* be used for.

### When to create an ADR

If `${1}` introduces or codifies a non-trivial decision (new pattern, new dependency, new boundary), draft an ADR:
- File: `docs/adr/NNNN-<kebab-title>.md`
- NNNN = next sequential number; check `docs/adr/` for the highest existing.
- Use `docs/adr/0001-record-architecture-decisions.md` as the template.

Tell the user when you've created an ADR — they may want to discuss before merging.

### Don't

- Don't add docstrings that just restate the function signature.
- Don't write multi-paragraph essays. The reader is a future engineer in a hurry.
- Don't reference the current task or PR ("added in #123") — that rots.
