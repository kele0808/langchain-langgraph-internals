from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool


class TagMiddleware(AgentMiddleware):
    def before_agent(self, state, runtime):
        return None

    def after_agent(self, state, runtime):
        return None


class Script(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


@tool
def stock(sku: str) -> str:
    """Return on-hand units for a SKU."""
    return {"A7": "8"}[sku]


model = Script(
    responses=[
        AIMessage(content="", tool_calls=[{"name": "stock", "args": {"sku": "A7"}, "id": "c1"}]),
        AIMessage(content="8 units"),
    ]
)
agent = create_agent(model, tools=[stock], middleware=[TagMiddleware()])
nodes = sorted(agent.get_graph().nodes)
assert "model" in nodes and "tools" in nodes
assert "TagMiddleware.before_agent" in nodes
assert "TagMiddleware.after_agent" in nodes
result = agent.invoke({"messages": [HumanMessage("A7?")]}, {"recursion_limit": 8})
assert result["messages"][-1].content == "8 units"
print(len(result["messages"]), [n for n in nodes if "Tag" in n or n in {"model", "tools"}])
