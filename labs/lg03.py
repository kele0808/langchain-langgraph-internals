from langgraph.graph import START, MessagesState, StateGraph
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage, RemoveMessage

base = [HumanMessage(content="A7", id="q"), AIMessage(content="7", id="a")]
fixed = add_messages(base, [AIMessage(content="8", id="a")])
extra = add_messages(fixed, [AIMessage(content="8", id="b")])
final = add_messages(extra, [RemoveMessage(id="a")])
assert [m.content for m in fixed] == ["A7", "8"]
assert [m.id for m in final] == ["q", "b"]
builder = StateGraph(MessagesState)
builder.add_node("edit", lambda s: {"messages": [AIMessage(content="8", id="a")]})
builder.add_edge(START, "edit")
observed = builder.compile().invoke({"messages": base})
assert observed["messages"] == fixed
print([[m.id for m in stage] for stage in (base, fixed, extra, final)])
