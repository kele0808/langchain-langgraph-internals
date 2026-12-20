from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool

bound = []

class Script(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        schemas = [convert_to_openai_tool(item) for item in tools]
        bound.append(schemas[0]["function"]["name"])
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
assert msgs[2].tool_call_id == "c1" and msgs[2].content == "8"
assert bound == ["stock", "stock"]
print(type(agent).__name__, bound, [(m.type, m.content) for m in msgs])
