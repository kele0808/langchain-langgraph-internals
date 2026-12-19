from typing import TypedDict
from langgraph.graph import StateGraph, START
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

class State(TypedDict):
    order: str
    approved: bool

events = []
def review(s):
    events.append("enter")
    ok = interrupt({"order": s["order"]})
    events.append("answered")
    return {"approved": ok is True}

b = StateGraph(State)
b.add_node("review", review)
b.add_edge(START, "review")
g = b.compile(checkpointer=InMemorySaver())
cfg = {"configurable": {"thread_id": "order-42"}}
paused = g.invoke({"order": "42", "approved": False}, cfg)
assert paused["__interrupt__"][0].value == {"order": "42"}
assert g.get_state(cfg).next == ("review",)
done = g.invoke(Command(resume=True), cfg)
assert done["approved"] and events == ["enter", "enter", "answered"]
print(events, done["approved"])
