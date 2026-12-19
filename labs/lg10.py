from collections import Counter
from typing import TypedDict
from langgraph.graph import StateGraph, START
from langgraph.types import RetryPolicy
from langgraph.checkpoint.memory import InMemorySaver

class State(TypedDict):
    x: int
    y: int

calls = Counter()
def good(s):
    calls["x"] += 1
    return {"x": 8}

def unstable(s):
    calls["y"] += 1
    if calls["y"] <= 2:
        raise TimeoutError("offline")
    return {"y": 3}

b = StateGraph(State)
b.add_node("good", good)
b.add_node("unstable", unstable, retry_policy=RetryPolicy(
    max_attempts=2, initial_interval=0.001, jitter=False, retry_on=TimeoutError))
b.add_edge(START, "good")
b.add_edge(START, "unstable")
saver = InMemorySaver()
g = b.compile(checkpointer=saver)
cfg = {"configurable": {"thread_id": "recover"}}
try:
    g.invoke({"x": 0, "y": 0}, cfg, durability="sync")
except TimeoutError:
    assert calls == {"x": 1, "y": 2}
    assert any(k == "x" and v == 8 for _, k, v in saver.get_tuple(cfg).pending_writes)
else:
    raise AssertionError("expected failure")
result = g.invoke(None, cfg)
assert result == {"x": 8, "y": 3} and calls == {"x": 1, "y": 3}
print(result, calls["x"], calls["y"])
