from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool


@tool
def stock(sku: str) -> str:
    """Return the number of units for this SKU."""
    return {"A7": "8", "B2": "3"}[sku]


class Local(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        assert [t.name for t in tools] == ["stock"]
        schemas = [convert_to_openai_tool(item) for item in tools]
        assert [item["function"]["name"] for item in schemas] == ["stock"]
        return self.bind(tools=schemas, **kwargs)


def plan(key, name, args):
    return AIMessage(content="", tool_calls=[
        {"id": key, "name": name, "args": args}
    ])


def run(*plans):
    model = Local(responses=[*plans, AIMessage(content="done")])
    graph = create_agent(model, tools=[stock])
    return graph.invoke({"messages": [HumanMessage(content="A7?")]})["messages"]


history = run(plan("a", "stocks", {}), plan("b", "stock", {}),
              plan("c", "stock", {"sku": "A7"}))
answers = [(m.tool_call_id, m.status) for m in history if m.type == "tool"]
assert answers == [("a", "error"), ("b", "error"), ("c", "success")]
assert history[-2].content == "8"
print(answers)

try:
    run(plan("d", "stock", {"sku": "X"}))
except KeyError as exc:
    assert exc.args == ("X",)
    print(type(exc).__name__, exc.args[0])
else:
    raise AssertionError("unexpected recovery")
