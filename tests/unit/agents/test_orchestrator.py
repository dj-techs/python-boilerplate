"""Unit tests for the agent orchestrator.

The Anthropic client is fully mocked. We're verifying loop control flow,
not the model itself.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from app.agents.base import Tool
from app.agents.orchestrator import Orchestrator


def _text_block(text: str) -> SimpleNamespace:
    return SimpleNamespace(type="text", text=text)


def _tool_use_block(*, id: str, name: str, input: dict[str, Any]) -> SimpleNamespace:
    return SimpleNamespace(type="tool_use", id=id, name=name, input=input)


def _response(*, stop_reason: str, content: list[Any], usage: dict[str, int] | None = None) -> SimpleNamespace:
    u = usage or {"input_tokens": 10, "output_tokens": 5}
    return SimpleNamespace(
        stop_reason=stop_reason,
        content=content,
        usage=SimpleNamespace(
            input_tokens=u["input_tokens"],
            output_tokens=u["output_tokens"],
            cache_read_input_tokens=u.get("cache_read_input_tokens", 0),
            cache_creation_input_tokens=u.get("cache_creation_input_tokens", 0),
        ),
    )


def _client(responses: list[SimpleNamespace]) -> Any:
    """Build a mock Anthropic client that returns `responses` in order."""
    iterator = iter(responses)

    class _Messages:
        async def create(self, **_: Any) -> Any:
            return next(iterator)

    return SimpleNamespace(messages=_Messages())


@pytest.mark.unit
async def test_orchestrator_returns_text_on_end_turn() -> None:
    client = _client([_response(stop_reason="end_turn", content=[_text_block("hello")])])
    orch = Orchestrator(name="test", tools=[], client=client)

    result = await orch.run("hi")

    assert result.completed is True
    assert result.output == "hello"
    assert result.iterations == 1
    assert result.input_tokens == 10
    assert result.output_tokens == 5
    assert result.stop_reason == "end_turn"


@pytest.mark.unit
async def test_orchestrator_invokes_tool_then_completes() -> None:
    captured: dict[str, Any] = {}

    async def my_handler(args: dict[str, Any]) -> dict[str, Any]:
        captured["called_with"] = args
        return {"ok": True}

    tool = Tool(
        name="my_tool",
        description="Test tool.",
        input_schema={
            "type": "object",
            "properties": {"x": {"type": "integer"}},
            "required": ["x"],
            "additionalProperties": False,
        },
        handler=my_handler,
    )

    client = _client([
        _response(
            stop_reason="tool_use",
            content=[_tool_use_block(id="t1", name="my_tool", input={"x": 42})],
        ),
        _response(stop_reason="end_turn", content=[_text_block("done")]),
    ])

    orch = Orchestrator(name="test", tools=[tool], client=client)
    result = await orch.run("use the tool")

    assert result.completed is True
    assert result.iterations == 2
    assert captured == {"called_with": {"x": 42}}
    assert result.tool_calls == [{"name": "my_tool", "ok": True}]


@pytest.mark.unit
async def test_orchestrator_rejects_invalid_tool_args(mocker) -> None:
    handler = mocker.AsyncMock()
    tool = Tool(
        name="strict",
        description="Strict schema.",
        input_schema={
            "type": "object",
            "properties": {"x": {"type": "integer"}},
            "required": ["x"],
            "additionalProperties": False,
        },
        handler=handler,
    )

    client = _client([
        _response(
            stop_reason="tool_use",
            content=[_tool_use_block(id="t1", name="strict", input={"x": "not-an-int"})],
        ),
        _response(stop_reason="end_turn", content=[_text_block("recovered")]),
    ])

    orch = Orchestrator(name="test", tools=[tool], client=client)
    result = await orch.run("trigger")

    handler.assert_not_called()
    assert result.tool_calls == [{"name": "strict", "ok": False, "error": "invalid_args"}]


@pytest.mark.unit
async def test_orchestrator_handles_unknown_tool() -> None:
    client = _client([
        _response(
            stop_reason="tool_use",
            content=[_tool_use_block(id="t1", name="nope", input={})],
        ),
        _response(stop_reason="end_turn", content=[_text_block("ok")]),
    ])

    orch = Orchestrator(name="test", tools=[], client=client)
    result = await orch.run("trigger")

    assert result.tool_calls == [{"name": "nope", "ok": False, "error": "unknown"}]


@pytest.mark.unit
async def test_orchestrator_stops_at_max_iterations() -> None:
    # Always returns tool_use for a tool that always succeeds — would loop forever.
    async def loop_handler(_args: dict[str, Any]) -> dict[str, Any]:
        return {}

    tool = Tool(
        name="loop",
        description="Always-callable.",
        input_schema={"type": "object", "properties": {}, "additionalProperties": False},
        handler=loop_handler,
    )

    responses = [
        _response(
            stop_reason="tool_use",
            content=[_tool_use_block(id=f"t{i}", name="loop", input={})],
        )
        for i in range(10)
    ]

    orch = Orchestrator(name="test", tools=[tool], client=_client(responses), max_iterations=3)
    result = await orch.run("loop forever")

    assert result.completed is False
    assert result.stop_reason == "max_iterations"
    assert result.iterations == 3
    assert len(result.tool_calls) == 3
