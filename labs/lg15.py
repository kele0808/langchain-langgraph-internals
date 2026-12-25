from typing import Annotated, TypedDict
import operator
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.errors import GraphRecursionError
from langgraph.graph import START, StateGraph


class State(TypedDict):
    n: Annotated[int, operator.add]


def bump(state: State):
    return {"n": 1}


builder = StateGraph(State)
builder.add_node("bump", bump)
builder.add_edge(START, "bump")
builder.add_edge("bump", "bump")
graph = builder.compile()

try:
    graph.invoke({"n": 0}, {"recursion_limit": 3})
    raise AssertionError("expected GraphRecursionError")
except GraphRecursionError:
    pass

paused = builder.compile(checkpointer=InMemorySaver(), interrupt_before=["bump"])
cfg = {"configurable": {"thread_id": "lg15"}}
paused.invoke({"n": 0}, cfg)
snapshot = paused.get_state(cfg)
assert snapshot.next == ("bump",)
assert snapshot.values["n"] == 0
print("limit-hit", snapshot.next[0], snapshot.values["n"])
