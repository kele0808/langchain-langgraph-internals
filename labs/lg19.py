from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.config import get_store
from langgraph.graph import START, StateGraph
from langgraph.store.memory import InMemoryStore


store = InMemoryStore()
store.put(("users", "u1"), "pref", {"tone": "brief", "sku": "A7"})
item = store.get(("users", "u1"), "pref")
assert item is not None and item.value["tone"] == "brief"
assert [hit.key for hit in store.search(("users", "u1"))] == ["pref"]


class State(TypedDict):
    note: str
    thread: str


def read_pref(state: State):
    shared = get_store()
    pref = shared.get(("users", "u1"), "pref")
    assert pref is not None
    return {"note": f"{pref.value['tone']}:{pref.value['sku']}", "thread": state["thread"]}


builder = StateGraph(State)
builder.add_node("read_pref", read_pref)
builder.add_edge(START, "read_pref")
graph = builder.compile(checkpointer=InMemorySaver(), store=store)

# Same long-term memory, two short-lived checkpoint threads.
a = graph.invoke({"note": "", "thread": "t1"}, {"configurable": {"thread_id": "t1"}})
b = graph.invoke({"note": "", "thread": "t2"}, {"configurable": {"thread_id": "t2"}})
assert a["note"] == b["note"] == "brief:A7"
assert a["thread"] != b["thread"]

# Mutate store between threads; later thread sees the update, earlier checkpoint does not replay it.
store.put(("users", "u1"), "pref", {"tone": "verbose", "sku": "A7"})
c = graph.invoke({"note": "", "thread": "t3"}, {"configurable": {"thread_id": "t3"}})
assert c["note"] == "verbose:A7"
assert graph.get_state({"configurable": {"thread_id": "t1"}}).values["note"] == "brief:A7"

print(a["note"], b["thread"], c["note"])
