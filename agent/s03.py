from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import MessagesState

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
app = graph.compile()

start = {"messages": [
    HumanMessage(content="A7", id="q"),
    AIMessage(content="7", id="a"),
]}
final = app.invoke(start)
channel = type(app.channels["messages"]).__name__
assert [m.id for m in final["messages"]] == ["q", "b"]
assert [m.content for m in final["messages"]] == ["A7", "8"]
print(channel, [m.id for m in final["messages"]])
