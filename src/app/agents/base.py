"""Shared types and protocols for the agent layer."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass(frozen=True, slots=True)
class Tool:
    """A typed tool the agent may call.

    The handler is an async callable that takes the validated args dict
    and returns a JSON-serializable result.
    """

    name: str
    description: str
    input_schema: dict[str, Any]
    handler: Any  # Callable[[dict[str, Any]], Awaitable[Any]] — kept loose to avoid Pydantic v1/v2 noise


@dataclass(slots=True)
class AgentResult:
    """Outcome of an agent run."""

    output: str | dict[str, Any]
    iterations: int
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_creation_tokens: int = 0
    completed: bool = True
    stop_reason: str = "end_turn"
    tool_calls: list[dict[str, Any]] = field(default_factory=list)

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class Agent(Protocol):
    """Anything that takes a request and returns an AgentResult."""

    name: str

    async def run(self, prompt: str, *, context: dict[str, Any] | None = None) -> AgentResult: ...
