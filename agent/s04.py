from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import MessagesState
from langgraph.prebuilt import ToolNode

@tool
def stock(sku: str) -> str:
    """Read stock."""
    return {"A7": "8"}[sku]

script = [
    AIMessage(content="", tool_calls=[
        {"id": "c1", "name": "stock", "args": {"sku": "A7"}}
    ]),
    AIMessage(content="8 units"),
]
turn = {"n": 0}

def model(_state):
    reply = script[turn["n"]]
    turn["n"] += 1
    return {"messages": [reply]}

def route(state):
    last = state["messages"][-1]
    if last.tool_calls:
        return "tools"
    return END

graph = StateGraph(MessagesState)
graph.add_node("model", model)
graph.add_node("tools", ToolNode([stock]))
graph.add_edge(START, "model")
graph.add_conditional_edges("model", route, ["tools", END])
graph.add_edge("tools", "model")
app = graph.compile()
result = app.invoke({"messages": [HumanMessage(content="A7?")]})
msgs = result["messages"]
assert [m.type for m in msgs] == ["human", "ai", "tool", "ai"]
assert msgs[2].tool_call_id == "c1"
edges = sorted(
    (edge.source, edge.target, edge.conditional) for edge in app.get_graph().edges
)
print(turn["n"], [(m.type, m.content) for m in msgs])
print(edges)
