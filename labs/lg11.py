from typing import TypedDict
from langgraph.graph import StateGraph, START
from langgraph.runtime import Runtime

class Parent(TypedDict):
    sku: str
    price: int

class Child(Parent):
    cost: int

class Context(TypedDict):
    markup: int

def quote(s: Child, runtime: Runtime[Context]):
    return {"price": s["cost"] + runtime.context["markup"]}

child = StateGraph(Child, context_schema=Context)
child.add_node("costing", lambda s: {"cost": {"A": 4}[s["sku"]]})
child.add_node("quote", quote)
child.add_edge(START, "costing")
child.add_edge("costing", "quote")

parent = StateGraph(Parent, context_schema=Context)
parent.add_node("pricing", child.compile())
parent.add_edge(START, "pricing")
parts = list(parent.compile().stream({"sku": "A", "price": 0},
             context={"markup": 3}, subgraphs=True, version="v2", stream_mode="values"))
root = [p["data"] for p in parts if not p["ns"]][-1]
nested = [p["data"] for p in parts if p["ns"]][-1]
assert root == {"sku": "A", "price": 7} and nested["cost"] == 4
print(sorted(root), sorted(nested), root["price"])
