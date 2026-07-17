from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class ToolCall:
    call_id: str
    name: str
    arguments: dict[str, Any]


@dataclass(frozen=True)
class ModelTurn:
    text: str = ""
    tool_calls: tuple[ToolCall, ...] = ()
    response_id: str | None = None


class AgentModel(Protocol):
    def respond(
        self,
        message: str,
        *,
        tool_outputs: list[dict[str, str]] | None = None,
        previous_response_id: str | None = None,
    ) -> ModelTurn: ...


@dataclass(frozen=True)
class AgentResult:
    answer: str
    steps: int
    tools_used: tuple[str, ...]


class ToolAgent:
    """Bounded planner/executor loop with explicit tool allow-list and trace."""

    def __init__(self, model: AgentModel, tools: dict[str, Any], max_steps: int = 5):
        if max_steps < 1:
            raise ValueError("max_steps must be positive")
        self.model = model
        self.tools = tools
        self.max_steps = max_steps

    def run(self, question: str) -> AgentResult:
        if not question.strip():
            raise ValueError("question is required")

        outputs: list[dict[str, str]] | None = None
        previous_response_id: str | None = None
        used: list[str] = []

        for step in range(1, self.max_steps + 1):
            turn = self.model.respond(
                question,
                tool_outputs=outputs,
                previous_response_id=previous_response_id,
            )
            previous_response_id = turn.response_id
            if not turn.tool_calls:
                if not turn.text.strip():
                    raise RuntimeError("model ended without an answer")
                return AgentResult(turn.text, step, tuple(used))

            outputs = []
            for call in turn.tool_calls:
                if call.name not in self.tools:
                    result = {"error": f"tool '{call.name}' is not allowed"}
                else:
                    try:
                        result = self.tools[call.name](**call.arguments)
                        used.append(call.name)
                    except Exception as exc:  # tool errors become model-visible evidence
                        result = {"error": str(exc)}
                outputs.append({"call_id": call.call_id, "output": json.dumps(result)})

        raise RuntimeError(f"agent exceeded the {self.max_steps}-step safety limit")
