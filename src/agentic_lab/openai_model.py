from __future__ import annotations

import json
import os
from typing import Any

from openai import OpenAI

from agentic_lab.agent import ModelTurn, ToolCall

SEARCH_TOOL = {
    "type": "function",
    "name": "search_knowledge",
    "description": "Search the local AI engineering knowledge base.",
    "parameters": {
        "type": "object",
        "properties": {"query": {"type": "string"}},
        "required": ["query"],
        "additionalProperties": False,
    },
    "strict": True,
}


class OpenAIResponsesModel:
    """Responses API adapter kept outside the domain loop for offline testing."""

    def __init__(self, model: str | None = None, client: Any | None = None):
        self.client = client or OpenAI()
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-5.6-luna")

    def respond(
        self,
        message: str,
        *,
        tool_outputs: list[dict[str, str]] | None = None,
        previous_response_id: str | None = None,
    ) -> ModelTurn:
        input_items: Any = message
        if tool_outputs:
            input_items = [
                {"type": "function_call_output", **tool_output} for tool_output in tool_outputs
            ]
        response = self.client.responses.create(
            model=self.model,
            instructions=(
                "Answer as an AI engineering assistant. Use the search tool for factual "
                "questions about the local knowledge base and cite returned document ids."
            ),
            input=input_items,
            tools=[SEARCH_TOOL],
            previous_response_id=previous_response_id,
        )
        calls = tuple(
            ToolCall(item.call_id, item.name, json.loads(item.arguments))
            for item in response.output
            if item.type == "function_call"
        )
        return ModelTurn(response.output_text or "", calls, response.id)
