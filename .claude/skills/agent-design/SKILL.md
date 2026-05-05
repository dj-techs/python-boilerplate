---
name: agent-design
description: Use when designing or reviewing multi-agent systems, tool registries, prompt design, or agent loops in this repo's `src/app/agents/` module. Triggers on agent/orchestrator/tool design questions, prompt engineering, or when modifying anthropic SDK code.
allowed-tools: Read, Grep, Glob, WebFetch
---

# Agent design skill

Apply when working on `src/app/agents/`. The patterns below are battle-tested for production multi-agent systems.

## Core principles

1. **Stateless workers, stateful orchestrator.** Each agent invocation is a pure function: `(prompt, context, tools) → response`. State (memory, conversation history, decisions) lives in the orchestrator, not inside agents.

2. **Bounded loops always.** Every agent run must have:
   - `max_iterations` — hard stop on tool-call cycles.
   - Token budget — sum of input + output tokens across iterations.
   - Wall-clock timeout.
   When any limit is hit, the agent must return a structured "incomplete" result, not raise.

3. **Tools are typed contracts.** A tool is `(JSON-Schema input, JSON-Schema output, async handler)`. Validate the model's tool args against the input schema before invoking. Validate the handler's return against the output schema before sending it back.

4. **Treat model output as untrusted data.** Never `eval` it, never concatenate it into SQL or shell, never hand it to another LLM as a system prompt without escaping.

5. **One concern per agent.** The "do everything" agent always under-performs N specialized agents with handoff. The orchestrator routes; the worker executes.

## Patterns

### Orchestrator → workers (most common)
- Orchestrator decides: "this is a billing question" → calls billing-agent.
- Worker has a narrow tool set, narrow system prompt, no knowledge of other agents.
- Orchestrator carries the conversation; workers are one-shot.

### Pipeline (sequential handoff)
- Use when stages are deterministic: extract → classify → enrich → write.
- Each stage validates its input against a schema. A bad schema match means the pipeline halts, not retries blindly.

### Map-reduce (parallel research)
- Fan out to N workers in parallel for independent sub-questions.
- Reduce step is itself an agent call, with the worker outputs as structured input.
- Hard cap N — even at 10 workers, this gets expensive fast.

### Critic loop (iterative refinement)
- Producer agent drafts. Critic agent reviews against rubric. Producer revises.
- Cap iterations at 2-3. More than that and you're paying for diminishing returns.

## Prompt design rules

- **System prompt = role + rules + format.** Never fluff. Under 500 tokens for most agents.
- **Few-shot examples in user-turn pairs.** Don't invent fake user messages — show real input/output pairs.
- **Output format**: prefer tool calls (structured by definition) or strict JSON schemas. Free-text outputs are debugging hell.
- **Refusal behavior**: tell the agent what to do when it lacks information. Default: emit a tool call asking for clarification, not a hallucinated answer.

## Caching

- Use Anthropic prompt caching (`cache_control: ephemeral`) on:
  - The system prompt (always, if reused across iterations).
  - Tool definitions (always — they're stable).
  - Long context blocks (RAG retrievals over ~1k tokens).
- Cache TTL is 5 minutes. Iteration loops within a single run reuse the cache; sleeps over 5 min do not.
- Measure hit rate via `usage.cache_read_input_tokens` / `usage.cache_creation_input_tokens`.

## Observability

- Trace every iteration: prompt hash, tools available, model, input tokens, output tokens, cache hits, tool calls made, duration.
- Log full conversations to a separate sink (not the main app log). Redact PII fields explicitly.
- Track per-conversation cost. Surface it in the response metadata so the orchestrator can enforce budgets.

## Things to avoid

- **Don't build a registry of "all our prompts" as one file.** Each agent owns its prompt next to its handler.
- **Don't share tool implementations across agents** unless the contract is identical. Copy-and-tweak is healthier than over-abstraction here.
- **Don't pass the full conversation history** to every worker call. Workers get only what they need; orchestrator manages history.
- **Don't build a custom LangChain.** Anthropic SDK + small dispatch loop is enough for 95% of cases. Reach for a framework only when you have a concrete need it solves.

## When designing, ask

1. What's the smallest set of tools this agent needs?
2. What's the failure mode if the model hallucinates a tool argument? Is the validator strict enough?
3. What's the cost ceiling per request? What enforces it?
4. How will I debug a bad output 3 weeks from now? (logs + traces or you'll regret it)
