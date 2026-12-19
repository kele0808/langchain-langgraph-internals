from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    sku: str
    qty: int

def lookup(state):
    return {"qty": {"A7": 8}[state["sku"]], "typo": 99}

builder = StateGraph(State)
builder.add_node("lookup", lookup)
builder.add_edge(START, "lookup")
builder.add_edge("lookup", END)
graph = builder.compile()
result = graph.invoke({"sku": "A7", "qty": 0})
assert result == {"sku": "A7", "qty": 8}
print(type(graph).__name__, type(graph.channels["qty"]).__name__, result)
