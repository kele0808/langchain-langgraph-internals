from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, StateGraph


class State(TypedDict):
    count: int


def inc(state: State):
    return {"count": state["count"] + 1}


builder = StateGraph(State)
builder.add_node("inc", inc)
builder.add_edge(START, "inc")
saver = InMemorySaver()
graph = builder.compile(checkpointer=saver)
cfg = {"configurable": {"thread_id": "lg16"}}
graph.invoke({"count": 0}, cfg)
tup = saver.get_tuple(cfg)
assert tup is not None
checkpoint = tup.checkpoint
meta = tup.metadata
assert set(checkpoint) >= {"v", "id", "ts", "channel_values", "channel_versions", "versions_seen"}
assert meta["source"] == "loop"
assert checkpoint["channel_values"]["count"] == 1
print(meta["source"], checkpoint["channel_values"]["count"], sorted(checkpoint.keys()))
