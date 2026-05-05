---
name: security-audit
description: Use when auditing Python code for security vulnerabilities — covers OWASP top 10 patterns relevant to web/AI services (injection, secrets, deserialization, SSRF, prompt injection in agent code). Triggers on "security review", "audit", or when modifying auth/db/HTTP/agent code.
allowed-tools: Read, Grep, Glob, Bash(ruff:*), Bash(gitleaks:*)
---

# Security audit skill

Treat this like a hostile review. The goal is to find what an attacker would.

## Audit checklist

### Injection
- **SQL**: f-string SQL, string concatenation in `text()`, raw `.execute(query)` with formatted strings. Must be parameterized.
- **Command**: `subprocess.run(..., shell=True)` with any user-derived value. `os.system`. `shlex.quote` is not always enough — prefer arg lists with `shell=False`.
- **LDAP / NoSQL / XPath**: same rules — parameterize.
- **Template**: Jinja `autoescape=False` over HTML output.

### Deserialization
- `pickle.load(s)` on anything from outside trust boundary. Includes: HTTP request bodies, Redis cache values written by external code, file uploads.
- `yaml.load` without `Loader=SafeLoader` — use `yaml.safe_load`.
- `eval`, `exec`, `compile` on dynamic input.

### Auth & sessions
- Hardcoded secrets — `SECRET_KEY = "..."`, `password = "..."`, API keys.
- JWT verified with `verify=False` or with `algorithms=None`.
- Password hashing not using `bcrypt`/`argon2` — flag any `hashlib.sha256(password)`.
- Missing CSRF protection on state-changing endpoints (if cookie auth is used).
- Session tokens in URLs.

### SSRF / outbound HTTP
- `httpx`/`requests` calls to a URL derived from user input without validation against an allowlist.
- `verify=False` on TLS connections.
- No timeout — `httpx.get(url)` without `timeout=` is a hang/DoS waiting to happen.
- Following redirects to internal IPs (link-local, RFC1918).

### File handling
- `open(user_path)` without path canonicalization + allowlist check (path traversal).
- ZIP/tar extraction without slip protection (`zipfile.extractall` on untrusted input).
- Storing uploads with the user's filename verbatim.

### Cryptography
- `random.random()`/`random.choice` for tokens — must be `secrets`.
- DES, MD5, SHA-1 for security purposes.
- ECB mode, fixed IV, hardcoded salt.

### Logging & error leakage
- Logging request bodies, headers (`Authorization`!), or stack traces to external sinks without redaction.
- Returning stack traces in HTTP error responses (only allowed when `APP_DEBUG=true` in dev).
- Verbose error messages that leak schema or internal paths.

### AI-specific (this repo's `agents/` module)
- **Prompt injection**: any user-controlled string concatenated into a system prompt or tool description without bounds. Treat user content as untrusted data, never as instructions.
- **Tool authorization**: agent tools that hit DB/files/APIs must check the caller's permissions explicitly — the agent runtime does not enforce them.
- **Output validation**: structured output from the model (JSON, tool args) must be parsed and validated against a schema before being acted on.
- **PII in logs**: agent traces capture full conversations — if user content includes PII, it must be redacted before logging.
- **Rate / cost limits**: every agent loop must have a `max_iterations` and a token budget. Unbounded loops burn money and are a DoS vector.

### Dependencies
- Known-CVE versions (run `pip-audit`).
- Untrusted packages (typosquats, recently-published copies of popular names).
- Pinning hygiene — production lockfile present and in CI.

## Output

```
## Security audit — <scope>

### Critical (fix before merge)
- [file:line] <pattern> — <attack scenario> — <fix>

### High
...

### Medium
...

### Informational / hardening
...

### Out of scope but worth a ticket
<...>
```

If a finding is dual-use or there's any ambiguity about exploitability, note it explicitly. **Never produce a working exploit** — describe the vulnerability and fix.
