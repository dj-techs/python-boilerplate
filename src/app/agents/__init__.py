"""Multi-agent orchestration on the Anthropic SDK.

Package layout:
    base.py         — protocols and shared types (Agent, Tool, Message)
    orchestrator.py — top-level dispatcher; routes tasks to workers
    tools.py        — registry of typed tools (input + output JSON schemas)
    workers/        — specialized agents (one file per role)

Design principles (see .claude/skills/agent-design/SKILL.md):
    1. Stateless workers. State lives in the orchestrator.
    2. Bounded loops. Every run has max_iterations + token budget.
    3. Tools = typed contracts. Validate args in, validate return out.
    4. Treat model output as untrusted data.
    5. One concern per agent.
"""

from __future__ import annotations

from app.agents.base import Agent, AgentResult, Tool
from app.agents.orchestrator import Orchestrator

__all__ = ["Agent", "AgentResult", "Orchestrator", "Tool"]
