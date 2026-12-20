from typing import Annotated, TypedDict

from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langgraph.config import get_stream_writer
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages


class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


model = FakeMessagesListChatModel(responses=[AIMessage(content="8 units left")])


def agent(state: State):
    writer = get_stream_writer()
    writer({"phase": "before-model"})
    reply = model.invoke(state["messages"])
    writer({"phase": "after-model", "chars": len(reply.content)})
    return {"messages": [reply]}


builder = StateGraph(State)
builder.add_node("agent", agent)
builder.add_edge(START, "agent")
graph = builder.compile()

events = list(
    graph.stream(
        {"messages": [HumanMessage(content="stock?")]},
        stream_mode=["updates", "messages", "custom"],
    )
)
kinds = [kind for kind, _payload in events]
assert kinds.count("custom") == 2
assert "updates" in kinds and "messages" in kinds
custom = [payload for kind, payload in events if kind == "custom"]
assert custom[0]["phase"] == "before-model"
assert custom[1]["phase"] == "after-model"
updates = [payload for kind, payload in events if kind == "updates"]
assert "agent" in updates[0]
messages = [payload for kind, payload in events if kind == "messages"]
assert messages  # fake model yields at least one messages-mode event

print(kinds, custom[1]["chars"])
