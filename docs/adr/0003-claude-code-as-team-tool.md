# 3. Claude Code as a first-class team tool

Date: 2026-04-30
Status: Accepted

## Context

The team is already using AI assistance ad-hoc — different IDE
plugins, different prompting habits, different review quality. We want
to make AI usage:

- **Consistent** — the same review checklist for everyone.
- **Auditable** — versioned in the repo; visible in PRs.
- **Safe** — secrets blocked at write-time, not just at commit.
- **Fast** — slash commands and skills replace the same prompts being
  retyped daily.

## Decision

We adopt Claude Code as the primary AI development surface and check
its configuration into the repository.

**What's in `.claude/`:**

| Component  | Purpose                                                       |
| ---------- | ------------------------------------------------------------- |
| `settings.json` | Permissions, env, hooks (shared by team)                  |
| `settings.local.json` | Personal overrides (gitignored)                     |
| `commands/` | Slash commands (`/review`, `/test-all`, `/bootstrap`, …)     |
| `skills/`   | Auto-activated skills (Python review, security audit, …)     |
| `agents/`   | Sub-agent definitions (code-reviewer, test-writer, …)        |
| `hooks/`    | Lifecycle hooks (secret scan, autoformat, session summary)   |
| `plugins/`  | Bundled plugin manifest for distributing this setup          |

**`CLAUDE.md`** at the project root is the single source of truth for
conventions and is loaded into every session.

**MCP servers** (`.mcp.json`) connect Claude to filesystem, Postgres
(read-only), and GitHub.

## Consequences

**Easier:**
- Code review consistency — `/review` runs the same checklist every
  time.
- Onboarding — new engineers inherit the team's prompt library.
- Secret hygiene — the PreCommit hook is automatic.
- Knowledge capture — skills encode patterns we'd otherwise re-derive.

**Harder:**
- Maintenance — when we change conventions in `CLAUDE.md`, slash
  commands and skills need an update. Mitigated by linking from
  CLAUDE.md to the relevant skills.
- Tool sprawl — easy to over-add commands and skills. Rule of thumb:
  if it's not used in a week, delete it.

**Impossible:**
- "Just use whatever AI tool you like" as a team norm. The tradeoff
  was deliberate.

## Alternatives considered

- **GitHub Copilot only.** No equivalent of slash commands or skills;
  no per-repo customization at our level of detail.
- **No checked-in AI tooling.** Falls back to the inconsistency
  problem we started with.
- **Both Cursor and Claude Code.** Adds maintenance burden of two
  configurations. Revisit if usage patterns demand it.

## References

- Project memory file: [`CLAUDE.md`](../../CLAUDE.md)
- Claude Code docs: https://docs.claude.com/claude-code
- Skills directory: [`.claude/skills/`](../../.claude/skills/)
