from typing import TypedDict, Annotated
from operator import add
from langgraph.graph import StateGraph, START
from langgraph.errors import InvalidUpdateError

class Plain(TypedDict):
    hits: list[str]

class Merge(TypedDict):
    hits: Annotated[list[str], add]

def run(schema):
    b = StateGraph(schema)
    for key in ("a", "b"):
        b.add_node(key, lambda s, k=key: {"hits": [k]})
        b.add_edge(START, key)
    return b.compile().invoke({"hits": ["seed"]})

try:
    run(Plain)
except InvalidUpdateError as exc:
    print(type(exc).__name__)
else:
    raise AssertionError("two writes should conflict")
result = run(Merge)
assert sorted(result["hits"]) == ["a", "b", "seed"]
print(sorted(result["hits"]))
