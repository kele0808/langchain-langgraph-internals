from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition


@tool
def stock(sku: str) -> str:
    """Return the number of units for this SKU."""
    return {"A7": "8", "B2": "3"}[sku]


def ask(sku, key):
    return {"name": "stock", "args": {"sku": sku}, "id": key}


question = HumanMessage(content="A7?")
request = AIMessage(content="", tool_calls=[ask("A7", "a")])
done = AIMessage(content="8 units")

model = FakeMessagesListChatModel(responses=[request, done])


def decide(state):
    return {"messages": [model.invoke(state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("decide", decide)
builder.add_node("tools", ToolNode([stock]))
builder.add_edge(START, "decide")
builder.add_conditional_edges("decide", tools_condition)
builder.add_edge("tools", "decide")
graph = builder.compile()

history = graph.invoke({"messages": [question]}, {"recursion_limit": 8})["messages"]
assert [m.type for m in history] == ["human", "ai", "tool", "ai"]
assert (history[2].tool_call_id, history[2].content) == ("a", "8")
print([(m.type, m.content) for m in history])
