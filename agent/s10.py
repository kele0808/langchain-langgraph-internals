from typing import TypedDict
from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

class Script(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        schemas = [convert_to_openai_tool(item) for item in tools]
        return self.bind(tools=schemas, **kwargs)

reads, ledger = [], {}

@tool
def stock(sku: str) -> str:
    """Read available inventory."""
    reads.append(sku)
    return str({"A7": 8}[sku])

class Order(TypedDict):
    order_id: str
    sku: str
    qty: int
    available: int
    approved: bool
    status: str

def inspect_stock(state):
    ask = AIMessage(content="", tool_calls=[
        {"name": "stock", "id": "t1", "args": {"sku": state["sku"]}}
    ])
    agent = create_agent(
        Script(responses=[ask, AIMessage(content="done")]),
        tools=[stock],
    )
    messages = agent.invoke({"messages": [("human", state["sku"])]})["messages"]
    answer = next(m for m in messages if m.type == "tool" and m.tool_call_id == "t1")
    return {"available": int(answer.content)}

def review(state):
    ok = interrupt({key: state[key] for key in ("order_id", "sku", "qty", "available")})
    return {"approved": ok is True}

def reserve(state):
    payload = (state["sku"], state["qty"])
    if ledger.setdefault(state["order_id"], payload) != payload:
        raise ValueError("order id already used for a different payload")
    return {"status": "reserved"}

builder = StateGraph(Order)
builder.add_node("inspect_stock", inspect_stock)
builder.add_node("review", review)
builder.add_node("reserve", reserve)
builder.add_node("reject", lambda _state: {"status": "rejected"})
builder.add_edge(START, "inspect_stock")
builder.add_conditional_edges(
    "inspect_stock",
    lambda state: "review" if 0 < state["qty"] <= state["available"] else "reject",
)
builder.add_conditional_edges(
    "review",
    lambda state: "reserve" if state["approved"] else "reject",
)
builder.add_edge("reserve", END)
builder.add_edge("reject", END)
graph = builder.compile(checkpointer=InMemorySaver())

for key, qty, approval in [("a", 2, True), ("b", 1, False), ("c", 9, None)]:
    config = {"configurable": {"thread_id": key}}
    state = graph.invoke({
        "order_id": key, "sku": "A7", "qty": qty,
        "available": 0, "approved": False, "status": "new",
    }, config)
    if approval is not None:
        assert state["__interrupt__"][0].value["available"] == 8
        state = graph.invoke(Command(resume=approval), config)
    assert state["status"] == ("reserved" if key == "a" else "rejected")
    print(key, state["status"])
assert reads == ["A7", "A7", "A7"] and ledger == {"a": ("A7", 2)}
