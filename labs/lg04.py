from typing import Annotated, Literal, TypedDict
from operator import add
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command

class State(TypedDict):
    qty: int
    log: Annotated[list[str], add]

def choose(s: State) -> Command[Literal["buy", "wait"]]:
    return Command(update={"log": ["checked"]},
                   goto="buy" if s["qty"] > 0 else "wait")

b = StateGraph(State)
b.add_node("choose", choose)
b.add_node("buy", lambda s: {"log": ["buy"]})
b.add_node("wait", lambda s: {"log": ["wait"]})
b.add_node("audit", lambda s: {"log": ["audit"]})
b.add_edge(START, "choose")
b.add_edge("choose", "audit")
b.add_conditional_edges("buy", lambda s: END if s["qty"] <= 1 else "wait")
g = b.compile()
for n, expected in [(0, ["wait"]), (1, ["buy"]), (2, ["buy", "wait"])]:
    log = g.invoke({"qty": n, "log": []})["log"]
    assert log[0] == "checked" and sorted(log[1:]) == ["audit", *expected]
    print(n, log[0], sorted(log[1:]))
