from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool

events = []

class Script(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        schemas = [convert_to_openai_tool(item) for item in tools]
        return self.bind(tools=schemas, **kwargs)

class Audit(AgentMiddleware):
    def before_model(self, state, runtime):
        events.append("before")

    def wrap_tool_call(self, request, handler):
        events.append("wrap:" + request.tool_call["id"])
        return handler(request)

    def after_model(self, state, runtime):
        events.append("after")

@tool
def stock(sku: str) -> str:
    """Read stock."""
    return {"A7": "8"}[sku]

ask = AIMessage(content="", tool_calls=[
    {"id": "c1", "name": "stock", "args": {"sku": "A7"}}
])
agent = create_agent(
    Script(responses=[ask, AIMessage(content="8 units")]),
    tools=[stock],
    middleware=[Audit()],
)
result = agent.invoke({"messages": [("human", "A7?")]})
nodes = sorted(agent.get_graph().nodes)
assert events == ["before", "after", "wrap:c1", "before", "after"]
assert "Audit.before_model" in nodes and "Audit.after_model" in nodes
assert [m.type for m in result["messages"]] == ["human", "ai", "tool", "ai"]
print(" ".join(events))
print(nodes)
