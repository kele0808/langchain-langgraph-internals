from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, StateGraph
from langgraph.types import Command, interrupt


class State(TypedDict):
    log: list[str]


def approve(state: State):
    decision = interrupt("need-approval")
    return {"log": state["log"] + [f"enter:{decision}"]}


builder = StateGraph(State)
builder.add_node("approve", approve)
builder.add_edge(START, "approve")
graph = builder.compile(checkpointer=InMemorySaver())
cfg = {"configurable": {"thread_id": "lg17"}}
first = graph.invoke({"log": []}, cfg)
assert "__interrupt__" in first
assert first["__interrupt__"][0].value == "need-approval"
second = graph.invoke(Command(resume="yes"), cfg)
assert second["log"] == ["enter:yes"]
# Resume again on a fresh interrupt path would need a new run; one resume consumed.
third = graph.invoke({"log": ["seed"]}, {"configurable": {"thread_id": "lg17-b"}})
assert "__interrupt__" in third
print(first["__interrupt__"][0].value, second["log"], "seed-paused")
