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


question = HumanMessage(content="A7?")
request = AIMessage(content="", tool_calls=[ask("A7", "a")])
done = AIMessage(content="8 units")

model = Local(responses=[request, done])
graph = create_agent(model, tools=[stock])

history = graph.invoke({"messages": [question]}, {"recursion_limit": 8})["messages"]
assert [m.type for m in history] == ["human", "ai", "tool", "ai"]
assert (history[2].tool_call_id, history[2].content) == ("a", "8")
print([(m.type, m.content) for m in history])
