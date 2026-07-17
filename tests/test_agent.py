from agentic_lab.agent import ModelTurn, ToolAgent, ToolCall


class FakeModel:
    def __init__(self):
        self.turn = 0

    def respond(self, message, *, tool_outputs=None, previous_response_id=None):
        self.turn += 1
        if self.turn == 1:
            return ModelTurn(
                tool_calls=(ToolCall("call-1", "add", {"left": 2, "right": 3}),),
                response_id="response-1",
            )
        assert tool_outputs == [{"call_id": "call-1", "output": "5"}]
        assert previous_response_id == "response-1"
        return ModelTurn(text="El resultado es 5.", response_id="response-2")


def test_agent_executes_tool_and_returns_trace():
    agent = ToolAgent(FakeModel(), {"add": lambda left, right: left + right})

    result = agent.run("¿Cuánto es dos más tres?")

    assert result.answer == "El resultado es 5."
    assert result.steps == 2
    assert result.tools_used == ("add",)
