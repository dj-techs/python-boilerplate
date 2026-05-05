"""Tool registry. Tools are typed contracts the agent may invoke.

Adding a new tool:
    1. Define the input schema (JSON Schema dict).
    2. Write the async handler — takes the validated args, returns JSON.
    3. Register via `register_tool(...)` at module level.

The orchestrator validates model-supplied args against `input_schema`
before calling the handler. Treat the handler's input as untrusted.
"""

from __future__ import annotations

from typing import Any

from app.agents.base import Tool

_REGISTRY: dict[str, Tool] = {}


def register_tool(tool: Tool) -> None:
    if tool.name in _REGISTRY:
        msg = f"Tool {tool.name!r} already registered."
        raise ValueError(msg)
    _REGISTRY[tool.name] = tool


def get_tool(name: str) -> Tool:
    return _REGISTRY[name]


def all_tools() -> list[Tool]:
    return list(_REGISTRY.values())


# ----- Example tool: get_current_time -----
async def _get_current_time(_args: dict[str, Any]) -> dict[str, str]:
    import datetime as dt

    return {"now": dt.datetime.now(dt.timezone.utc).isoformat()}


register_tool(
    Tool(
        name="get_current_time",
        description="Return the current UTC time in ISO 8601 format.",
        input_schema={"type": "object", "properties": {}, "additionalProperties": False},
        handler=_get_current_time,
    )
)
