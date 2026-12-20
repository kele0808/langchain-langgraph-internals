from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

class Script(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        schemas = [convert_to_openai_tool(item) for item in tools]
        return self.bind(tools=schemas, **kwargs)

reads = []

@tool
def stock(sku: str) -> str:
    """Read stock."""
    reads.append(sku)
    return {"A7": "8"}[sku]

ask = AIMessage(content="", tool_calls=[
    {"id": "c1", "name": "stock", "args": {"sku": "A7"}}
])
agent = create_agent(
    Script(responses=[ask, AIMessage(content="8 units")]),
    tools=[stock],
    middleware=[HumanInTheLoopMiddleware(interrupt_on={"stock": True})],
    checkpointer=InMemorySaver(),
)
config = {"configurable": {"thread_id": "order-1"}}
paused = agent.invoke({"messages": [("human", "A7?")]}, config)
assert reads == []
assert [m.type for m in paused["messages"]] == ["human", "ai"]
request = paused["__interrupt__"][0].value
assert request["action_requests"][0]["name"] == "stock"

done = agent.invoke(Command(resume={"decisions": [{"type": "approve"}]}), config)
assert reads == ["A7"]
assert [m.type for m in done["messages"]] == ["human", "ai", "tool", "ai"]
assert done["messages"][2].tool_call_id == "c1"
print(reads, [m.type for m in paused["messages"]], [m.type for m in done["messages"]])
