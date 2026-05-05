"""Single-agent loop with tool-use against the Anthropic SDK.

Invariants (see SKILL.md):
    - max_iterations is enforced: the loop exits cleanly when hit.
    - token budget is tracked across iterations; we surface usage in AgentResult.
    - Tool args are validated against the registered input_schema before invoke.
    - System prompt + tools use ephemeral cache_control to keep cost low.
    - Model output is never executed — only its tool calls (validated) and text.

For multi-agent patterns (orchestrator → workers, pipelines, map-reduce),
compose multiple `Orchestrator` instances. Don't bake them into one class.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import jsonschema
from anthropic import AsyncAnthropic

from app.agents.base import AgentResult, Tool
from app.agents.tools import all_tools, get_tool
from app.config import settings
from app.core.logging import get_logger

if TYPE_CHECKING:
    from collections.abc import Sequence

logger = get_logger(__name__)

DEFAULT_SYSTEM = (
    "You are a careful assistant. Use tools when they help. "
    "If you do not know an answer, say so — do not guess."
)


class Orchestrator:
    """A single tool-using agent loop."""

    def __init__(
        self,
        *,
        name: str = "default",
        system: str = DEFAULT_SYSTEM,
        tools: Sequence[Tool] | None = None,
        max_iterations: int = 8,
        max_output_tokens: int | None = None,
        client: AsyncAnthropic | None = None,
    ) -> None:
        self.name = name
        self._system = system
        self._tools = list(tools) if tools is not None else all_tools()
        self._max_iterations = max_iterations
        self._max_output_tokens = max_output_tokens or settings.anthropic.max_tokens
        self._client = client or AsyncAnthropic(
            api_key=(
                settings.anthropic.api_key.get_secret_value()
                if settings.anthropic.api_key
                else None
            ),
        )

    async def run(
        self, prompt: str, *, context: dict[str, Any] | None = None
    ) -> AgentResult:
        messages: list[dict[str, Any]] = [{"role": "user", "content": prompt}]
        usage = {"in": 0, "out": 0, "cache_read": 0, "cache_create": 0}
        tool_calls: list[dict[str, Any]] = []

        for iteration in range(1, self._max_iterations + 1):
            response = await self._client.messages.create(
                model=settings.anthropic.model,
                max_tokens=self._max_output_tokens,
                system=[
                    {
                        "type": "text",
                        "text": self._system,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                tools=self._anthropic_tools(),
                messages=messages,
            )

            usage["in"] += response.usage.input_tokens
            usage["out"] += response.usage.output_tokens
            usage["cache_read"] += getattr(response.usage, "cache_read_input_tokens", 0) or 0
            usage["cache_create"] += getattr(response.usage, "cache_creation_input_tokens", 0) or 0

            if response.stop_reason == "end_turn":
                text = self._extract_text(response.content)
                logger.info(
                    "agent.complete",
                    name=self.name,
                    iterations=iteration,
                    tokens=usage["in"] + usage["out"],
                )
                return AgentResult(
                    output=text,
                    iterations=iteration,
                    input_tokens=usage["in"],
                    output_tokens=usage["out"],
                    cache_read_tokens=usage["cache_read"],
                    cache_creation_tokens=usage["cache_create"],
                    tool_calls=tool_calls,
                )

            if response.stop_reason == "tool_use":
                tool_results = await self._handle_tool_calls(response.content, tool_calls)
                # Append assistant turn + tool results, then loop.
                messages.append({"role": "assistant", "content": response.content})
                messages.append({"role": "user", "content": tool_results})
                continue

            # Any other stop_reason (max_tokens, stop_sequence, etc.) — bail out cleanly.
            text = self._extract_text(response.content)
            logger.warning(
                "agent.early_stop",
                name=self.name,
                stop_reason=response.stop_reason,
                iterations=iteration,
            )
            return AgentResult(
                output=text,
                iterations=iteration,
                input_tokens=usage["in"],
                output_tokens=usage["out"],
                cache_read_tokens=usage["cache_read"],
                cache_creation_tokens=usage["cache_create"],
                completed=False,
                stop_reason=response.stop_reason or "unknown",
                tool_calls=tool_calls,
            )

        logger.warning("agent.max_iterations", name=self.name)
        return AgentResult(
            output="(max iterations reached)",
            iterations=self._max_iterations,
            input_tokens=usage["in"],
            output_tokens=usage["out"],
            cache_read_tokens=usage["cache_read"],
            cache_creation_tokens=usage["cache_create"],
            completed=False,
            stop_reason="max_iterations",
            tool_calls=tool_calls,
        )

    # ----- internals -----
    def _anthropic_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": t.name,
                "description": t.description,
                "input_schema": t.input_schema,
                "cache_control": {"type": "ephemeral"},
            }
            for t in self._tools
        ]

    @staticmethod
    def _extract_text(content: list[Any]) -> str:
        return "".join(getattr(b, "text", "") for b in content if getattr(b, "type", None) == "text")

    async def _handle_tool_calls(
        self, content: list[Any], log: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        for block in content:
            if getattr(block, "type", None) != "tool_use":
                continue
            tool_name = block.name
            tool_input: dict[str, Any] = block.input or {}

            try:
                tool = get_tool(tool_name)
            except KeyError:
                results.append(self._tool_error(block.id, f"Unknown tool: {tool_name!r}"))
                log.append({"name": tool_name, "ok": False, "error": "unknown"})
                continue

            try:
                jsonschema.validate(tool_input, tool.input_schema)
            except jsonschema.ValidationError as e:
                results.append(self._tool_error(block.id, f"Invalid args: {e.message}"))
                log.append({"name": tool_name, "ok": False, "error": "invalid_args"})
                continue

            try:
                output = await tool.handler(tool_input)
            except Exception as e:  # noqa: BLE001  # tool errors must not crash the loop
                logger.exception("agent.tool_error", tool=tool_name)
                results.append(self._tool_error(block.id, f"Tool failed: {e}"))
                log.append({"name": tool_name, "ok": False, "error": "handler"})
                continue

            results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(output),
                }
            )
            log.append({"name": tool_name, "ok": True})
        return results

    @staticmethod
    def _tool_error(tool_use_id: str, message: str) -> dict[str, Any]:
        return {
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "is_error": True,
            "content": message,
        }
