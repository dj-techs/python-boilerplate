# Agent layer design

`src/app/agents/` is the AI-orchestration layer. This doc covers the shape, the trade-offs, and how to extend it.

For day-to-day rules, see [`.claude/skills/agent-design/SKILL.md`](../.claude/skills/agent-design/SKILL.md). This doc is the deeper *why*.

---

## What lives here

```
src/app/agents/
  base.py          # Tool, Agent protocol, AgentResult dataclass
  tools.py         # Tool registry — typed contracts
  orchestrator.py  # Single tool-using agent loop with bounded iterations
```

What does NOT live here:

- API routes that *call* agents — those go in `app/api/v1/`.
- Domain logic the agent operates on — that stays in `app/domain/<context>/`.
- Long-running agent jobs — those become tasks in `app/workers/`.

---

## Core invariants

These are enforced in `orchestrator.py` and should hold for any new agent:

1. **Bounded loops.** Every run has `max_iterations`. No exceptions. The loop exits cleanly when hit, returning `AgentResult(completed=False, stop_reason="max_iterations")`.

2. **Token budget tracked.** `AgentResult` reports input / output / cache-read / cache-creation tokens. Callers can enforce per-request, per-user, or per-tenant budgets.

3. **Tool args validated.** Before invoking a tool handler, the orchestrator validates the model's args against `input_schema` (jsonschema). A malformed call yields a tool error, not a crash.

4. **Tool errors are recoverable.** If a tool handler raises, the loop sends `is_error=True` back to the model and continues. The model can self-correct.

5. **Untrusted output.** The orchestrator never `eval`s, never concatenates model text into prompts of other agents, never hands tool args to shells.

---

## The tool registry

Tools are registered at module import time in `tools.py`. Each one is a typed contract:

```python
register_tool(Tool(
    name="get_user",
    description="Look up a user by ID.",
    input_schema={
        "type": "object",
        "properties": {"id": {"type": "integer", "minimum": 1}},
        "required": ["id"],
        "additionalProperties": False,
    },
    handler=lookup_user_handler,  # async (args) -> JSON
))
```

Why a registry instead of passing tools per-agent? Two reasons:

1. **Cache-friendliness.** Anthropic's prompt cache benefits hugely from stable tool definitions. Building the same list once and reusing it lets the cache hit on every iteration.
2. **Audit-friendliness.** A single registry is the answer to "what can our agents do?"

If your team grows multiple sub-agents with disjoint tool sets, split the registry: `tools/billing.py`, `tools/research.py`, etc. The orchestrator constructor accepts an explicit `tools=` list.

---

## Patterns

### Single-agent loop (orchestrator.py)

The default. One model, one tool list, one loop. Use for: most user-facing agents, RAG + tools, classification with verification.

### Orchestrator → workers

A top-level orchestrator decides which specialist to call. Each specialist has a narrow tool set and a focused system prompt.

```python
billing_agent = Orchestrator(name="billing", tools=billing_tools, system=BILLING_PROMPT)
research_agent = Orchestrator(name="research", tools=research_tools, system=RESEARCH_PROMPT)

async def dispatch(user_request: str) -> str:
    intent = await classify(user_request)
    match intent:
        case "billing":
            return (await billing_agent.run(user_request)).output
        case "research":
            return (await research_agent.run(user_request)).output
```

The orchestrator carries conversation history; workers are one-shot.

### Map-reduce (parallel research)

For independent sub-questions, fan out:

```python
results = await asyncio.gather(*(
    Orchestrator(name=f"worker-{i}").run(q) for i, q in enumerate(questions)
))
synthesis = await Orchestrator(name="reducer").run(
    f"Synthesize:\n{format_results(results)}"
)
```

Cap concurrency with a semaphore — even at N=10 this gets expensive fast.

### Critic loop (iterative refinement)

Producer drafts → critic reviews against rubric → producer revises. Cap at 2-3 iterations.

---

## Caching

The orchestrator marks the system prompt and tool list with `cache_control: ephemeral`. Anthropic caches them for 5 minutes.

Cache hit math:
- First request in a run: pays the full input cost.
- Iterations 2..N within 5 min: read at ~10% of full cost.
- Sleep > 5 min and the cache is gone.

Measure with `usage.cache_read_input_tokens` (`AgentResult.cache_read_tokens`). If it's zero on iteration 2 of a same-run loop, your prompt is changing per-iteration — usually a bug.

---

## Observability

Every run logs (via `app.core.logging`):

- `agent.complete` — name, iterations, total tokens.
- `agent.early_stop` — non-`end_turn` stop reason.
- `agent.max_iterations` — budget hit.
- `agent.tool_error` — handler raised.

Per-iteration tracing via OpenTelemetry: each `client.messages.create` call is a span; tool calls are nested spans. This is wired in the orchestrator (TODO: add OTel spans — see `docs/adr/0002-agent-tracing.md` if the ADR exists yet).

---

## Adding a new agent

1. Decide: is this a new agent, or a new tool for an existing one? Most things should be tools.
2. If a new agent: add a system prompt next to its handler (don't put prompts in a "prompts" dir — they're tied to the agent's logic).
3. Define its tool set explicitly — don't use `all_tools()` unless you intend the full surface.
4. Set `max_iterations` and `max_output_tokens` based on a rough cost estimate per request.
5. Test the loop:
   - Unit test: mock the Anthropic client; verify tool dispatch, validation, max-iter behavior.
   - Integration test: real client (use `respx` to record cassettes if you want determinism in CI).

---

## Things to avoid

- **A single mega-agent with every tool.** Specialized agents always outperform.
- **Conversation history shared with every worker.** Workers get only what they need; orchestrator manages history.
- **Free-text outputs to act on.** Use tool calls or strict JSON schemas. Free text is debugging hell.
- **Custom framework on top of this.** If you outgrow the orchestrator in here, switch to a real framework (LangGraph, etc.) intentionally — don't keep growing this file.
