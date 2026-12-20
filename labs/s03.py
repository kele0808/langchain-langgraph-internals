from langchain_core.messages import HumanMessage, ToolMessage, AIMessage
from langgraph.graph import END, START, MessagesState, StateGraph


def correct(state):
    old = state["messages"][-1]
    assert old.content == "7"
    fixed = ToolMessage(content="8", id=old.id, tool_call_id=old.tool_call_id)
    return {"messages": [fixed]}


def report(state):
    answer = state["messages"][-1].content
    return {"messages": [AIMessage(content=answer + " units", id="final")]}


builder = StateGraph(MessagesState)
builder.add_sequence([correct, report])
builder.add_edge(START, "correct")
builder.add_edge("report", END)
graph = builder.compile()
initial = [
    HumanMessage(content="A7?", id="q"),
    AIMessage(content="", id="plan", tool_calls=[
        {"name": "stock", "args": {"sku": "A7"}, "id": "a"}
    ]),
    ToolMessage(content="7", id="receipt", tool_call_id="a"),
]
history = graph.invoke({"messages": initial})["messages"]
assert [m.id for m in history] == ["q", "plan", "receipt", "final"]
assert history[2].tool_call_id == "a" and initial[2].content == "7"
assert history[-1].content == "8 units"
print([(m.id, m.content) for m in history])
