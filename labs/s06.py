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


def ask(sku, key):
    return {"name": "stock", "args": {"sku": sku}, "id": key}


question = HumanMessage(content="A7 and B2?")
request = AIMessage(content="", tool_calls=[ask("A7", "a"), ask("B2", "b")])
model = Local(responses=[request, AIMessage(content="8 and 3")])
graph = create_agent(model, tools=[stock])

history = graph.invoke({"messages": [question]})["messages"]
calls = {c["id"]: c["args"]["sku"] for c in request.tool_calls}
assert len(calls) == len(request.tool_calls)
answers = [m for m in history if m.type == "tool"]
assert len(answers) == len(calls)
by_id = {m.tool_call_id: m.content for m in reversed(answers)}
assert set(by_id) == set(calls)
rows = [(k, sku, by_id[k]) for k, sku in calls.items()]
assert rows == [("a", "A7", "8"), ("b", "B2", "3")]
print(rows)
