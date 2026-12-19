from typing import Annotated, TypedDict
from operator import add
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

class State(TypedDict):
    skus: list[str]
    rows: Annotated[list[tuple[int, int]], add]
    total: int

def route(s):
    return [Send("read", {"i": i, "sku": key})
            for i, key in enumerate(s["skus"])] or END

def read(job):
    assert "skus" not in job
    return {"rows": [(job["i"], {"A": 8, "B": 3}[job["sku"]])]}

b = StateGraph(State)
b.add_node("read", read)
b.add_node("sum_rows", lambda s: {"total": sum(n for _, n in s["rows"])})
b.add_conditional_edges(START, route, ["read", END])
b.add_edge("read", "sum_rows")
g = b.compile()
for keys in (["A", "B", "A"], []):
    result = g.invoke({"skus": keys, "rows": [], "total": 0})
    assert result["total"] == (19 if keys else 0)
    assert len(result["rows"]) == len(keys)
    print(sorted(result["rows"]), result["total"])
