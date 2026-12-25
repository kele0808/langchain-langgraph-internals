from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool

class Script(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        schemas = [convert_to_openai_tool(item) for item in tools]
        assert [item["function"]["name"] for item in schemas] == ["stock"]
        return self.bind(tools=schemas, **kwargs)

@tool
def stock(sku: str) -> str:
    """Read stock."""
    return {"A7": "8"}[sku]

ask = AIMessage(content="", tool_calls=[
    {"id": "c1", "name": "stock", "args": {"sku": "A7"}}
])
model = Script(responses=[ask, AIMessage(content="8 units")])
agent = create_agent(model, tools=[stock])
result = agent.invoke({"messages": [("human", "A7?")]}, {"recursion_limit": 8})
msgs = result["messages"]
assert [m.type for m in msgs] == ["human", "ai", "tool", "ai"]
key = ask.tool_calls[0]["id"]
receipt, = [m for m in msgs if m.type == "tool" and m.tool_call_id == key]
assert (receipt.name, receipt.status, receipt.content) == ("stock", "success", "8")
print(type(agent).__name__, [(m.type, m.content) for m in msgs])
