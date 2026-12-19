from typing import Annotated, TypedDict
from operator import add
from langgraph.graph import StateGraph, START
from langgraph.checkpoint.memory import InMemorySaver

class State(TypedDict):
    count: Annotated[int, add]

b = StateGraph(State)
b.add_node("tick", lambda s: {"count": 1})
b.add_edge(START, "tick")
saver = InMemorySaver()
g = b.compile(checkpointer=saver)
for thread, expected in [("A", 1), ("A", 2), ("B", 1)]:
    cfg = {"configurable": {"thread_id": thread}}
    g.invoke({"count": 0}, cfg, durability="sync")
    snap = g.get_state(cfg)
    raw = saver.get_tuple(cfg)
    assert snap.values["count"] == expected and snap.next == ()
    assert raw.checkpoint["channel_values"]["count"] == expected
    assert "tick" in raw.checkpoint["versions_seen"]
    print(thread, expected, snap.next, snap.metadata["source"])
