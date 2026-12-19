from typing import TypedDict
from langgraph.graph import StateGraph, START

class State(TypedDict):
    x: int
    seen: int
    total: int

b = StateGraph(State)
b.add_node("inc", lambda s: {"x": s["x"] + 1})
b.add_node("observe", lambda s: {"seen": s["x"]})
b.add_node("join", lambda s: {"total": s["seen"] + s["x"]})
b.add_edge(START, "inc")
b.add_edge(START, "observe")
b.add_edge(["inc", "observe"], "join")
g = b.compile()
for limit in (1, 2):
    values = list(g.stream({"x": 5, "seen": 0, "total": 0},
                           {"max_concurrency": limit}, stream_mode="values"))
    trace = [(s["x"], s["seen"], s["total"]) for s in values]
    assert trace == [(5, 0, 0), (6, 5, 0), (6, 5, 11)]
    print(limit, trace)
