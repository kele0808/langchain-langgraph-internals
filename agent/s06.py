from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool

class Script(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        schemas = [convert_to_openai_tool(item) for item in tools]
        return self.bind(tools=schemas, **kwargs)

@tool
def stock(sku: str) -> str:
    """Read stock."""
    return {"A7": "8", "B2": "3"}[sku]

ask = AIMessage(content="", tool_calls=[
    {"id": "c1", "name": "stock", "args": {"sku": "A7"}},
    {"id": "c2", "name": "stock", "args": {"sku": "B2"}},
])
agent = create_agent(
    Script(responses=[ask, AIMessage(content="8 and 3")]),
    tools=[stock],
)
result = agent.invoke({"messages": [("human", "A7 and B2?")]})
tools = [m for m in result["messages"] if m.type == "tool"]
assert [m.tool_call_id for m in tools] == ["c1", "c2"]
assert [m.content for m in tools] == ["8", "3"]
assert [m.type for m in result["messages"]] == ["human", "ai", "tool", "tool", "ai"]
print([(m.tool_call_id, m.content) for m in tools])
