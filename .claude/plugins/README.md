# app-toolkit plugin

A bundled distribution of this repo's Claude Code workflows — commands, skills, sub-agents, hooks, MCP — packaged so another Python team can install the whole toolkit at once.

## What's included

| Component  | Source                          | Description                          |
| ---------- | ------------------------------- | ------------------------------------ |
| Commands   | `.claude/commands/*.md`         | Slash commands (`/review`, `/test-all`, …) |
| Skills     | `.claude/skills/*/SKILL.md`     | Auto-activated workflows             |
| Sub-agents | `.claude/agents/*.md`           | Specialized delegated agents         |
| Hooks      | `.claude/hooks/*.py`            | Lifecycle hooks (secret scan, format) |
| MCP        | `.mcp.json`                     | External tool servers                |

## Installing in another project

```bash
# From a sibling repo:
claude plugins install ../python-boilerplate/.claude/plugins/manifest.json
```

After installation, run `make dev` in the host project (or follow its setup instructions) to install the Python environment that the hooks expect.

## Customizing for your team

1. Edit `manifest.json` — change `name`, `author`, `homepage`.
2. Drop or rename components you don't need (e.g., remove `data-engineer.md` if you don't use Postgres).
3. Add team-specific permissions in `.claude/settings.json`.
4. Re-publish: `claude plugins publish .`

## Versioning

Bump `version` in `manifest.json` on every meaningful change. Use semver:
- **Major** — removed a command, changed a hook contract.
- **Minor** — added a command, skill, or agent.
- **Patch** — fixes, doc tweaks, no behavior change.
