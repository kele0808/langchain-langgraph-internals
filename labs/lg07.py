from typing import TypedDict
from langgraph.graph import StateGraph, START
from langgraph.config import get_stream_writer

class State(TypedDict):
    x: int
    source: str

def calculate(s):
    get_stream_writer()({"progress": 50})
    return {"x": s["x"] + 1}

b = StateGraph(State)
b.add_node("calculate", calculate)
b.add_edge(START, "calculate")
parts = list(b.compile().stream({"x": 1, "source": "p2"},
             stream_mode=["values", "updates", "custom"], version="v2"))
by_type = {p["type"]: p["data"] for p in parts}
assert by_type["updates"] == {"calculate": {"x": 2}}
assert by_type["values"] == {"x": 2, "source": "p2"}
assert by_type["custom"] == {"progress": 50}
assert all(p["ns"] == () for p in parts)
for name in sorted(by_type):
    print(name, by_type[name])
