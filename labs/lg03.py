from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import MessagesState, add_messages

base = [HumanMessage(content="A7", id="q"), AIMessage(content="7", id="a")]
fixed = add_messages(base, [AIMessage(content="8", id="a")])
extra = add_messages(fixed, [AIMessage(content="8", id="b")])
final = add_messages(extra, [RemoveMessage(id="a")])
assert [m.content for m in fixed] == ["A7", "8"]
assert [m.id for m in final] == ["q", "b"]

def edit(_state):
    return {"messages": [AIMessage(content="8", id="a")]}

def add(_state):
    return {"messages": [AIMessage(content="8", id="b")]}

def drop(_state):
    return {"messages": [RemoveMessage(id="a")]}

graph = StateGraph(MessagesState)
graph.add_node("edit", edit)
graph.add_node("add", add)
graph.add_node("drop", drop)
graph.add_edge(START, "edit")
graph.add_edge("edit", "add")
graph.add_edge("add", "drop")
graph.add_edge("drop", END)
merged = graph.compile().invoke({"messages": base})
assert [m.id for m in merged["messages"]] == ["q", "b"]
print([[m.id for m in stage] for stage in (base, fixed, extra, final)])
print([m.id for m in merged["messages"]])
