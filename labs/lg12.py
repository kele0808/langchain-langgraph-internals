from typing import TypedDict
from langgraph.graph import StateGraph, START
from langgraph.checkpoint.memory import InMemorySaver

class State(TypedDict):
    price: int
    total: int

b = StateGraph(State)
b.add_node("quote", lambda s: {"price": 8})
b.add_node("bill", lambda s: {"total": 2 * s["price"]})
b.add_edge(START, "quote")
b.add_edge("quote", "bill")
g = b.compile(checkpointer=InMemorySaver())
cfg = {"configurable": {"thread_id": "branch"}}
g.invoke({"price": 0, "total": 0}, cfg)
original = g.get_state(cfg)
mid = next(s for s in g.get_state_history(cfg) if s.next == ("bill",))
fork = g.update_state(mid.config, {"price": 6}, as_node="quote")
assert g.get_state(fork).next == ("bill",)
new = g.invoke(None, fork)
old = g.get_state(original.config).values
assert (old["total"], new["total"]) == (16, 12)
print(old, new)
