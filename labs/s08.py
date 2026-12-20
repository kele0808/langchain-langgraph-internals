from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from langchain.agents.middleware import wrap_tool_call
from langchain_core.messages import ToolMessage
from langchain_core.utils.function_calling import convert_to_openai_tool


reads = []


@tool
def stock(sku: str) -> str:
    """Return the number of units for this SKU."""
    reads.append(sku)
    return {"A7": "8", "B2": "3"}[sku]


class Local(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        assert [t.name for t in tools] == ["stock"]
        schemas = [convert_to_openai_tool(item) for item in tools]
        assert [item["function"]["name"] for item in schemas] == ["stock"]
        return self.bind(tools=schemas, **kwargs)


@wrap_tool_call
def public_only(request, handler):
    call = request.tool_call
    if call["args"].get("sku") != "A7":
        return ToolMessage(content="private", status="error",
                           tool_call_id=call["id"], name=call["name"])
    return handler(request)


def ask(sku, key):
    return {"name": "stock", "args": {"sku": sku}, "id": key}


question = HumanMessage(content="A7 and B2?")
request = AIMessage(content="", tool_calls=[ask("A7", "a"), ask("B2", "b")])
model = Local(responses=[request, AIMessage(content="8 and private")])
graph = create_agent(model, tools=[stock], middleware=[public_only])
history = graph.invoke({"messages": [question]})["messages"]
by_id = {m.tool_call_id: (m.status, m.content) for m in history if m.type == "tool"}
assert by_id == {"a": ("success", "8"), "b": ("error", "private")}
assert reads == ["A7"]
print(sorted(by_id.items()), reads)
