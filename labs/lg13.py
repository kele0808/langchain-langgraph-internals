from typing import TypedDict
from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command
from langchain_core.utils.function_calling import convert_to_openai_tool

class Script(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        schemas = [convert_to_openai_tool(item) for item in tools]
        assert [item["function"]["name"] for item in schemas] == ["stock"]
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

def inspect_stock(s):
    ask = AIMessage(content="", tool_calls=[
        {"name": "stock", "id": "t1", "args": {"sku": s["sku"]}}
    ])
    model = Script(responses=[ask, AIMessage(content="done")])
    agent = create_agent(model, tools=[stock])
    messages = agent.invoke({"messages": [("human", s["sku"])]})["messages"]
    key = ask.tool_calls[0]["id"]
    answer, = [m for m in messages if m.type == "tool" and m.tool_call_id == key]
    assert answer.name == "stock" and answer.status == "success"
    return {"available": int(answer.content)}

def review(s):
    ok = interrupt({k: s[k] for k in ("order_id", "sku", "qty", "available")})
    return {"approved": ok is True}

def reserve(s):
    payload = (s["sku"], s["qty"])
    if ledger.setdefault(s["order_id"], payload) != payload:
        raise ValueError("order id already used for a different payload")
    return {"status": "reserved"}

b = StateGraph(Order)
b.add_node("inspect_stock", inspect_stock)
b.add_node("review", review)
b.add_node("reserve", reserve)
b.add_node("reject", lambda s: {"status": "rejected"})
b.add_edge(START, "inspect_stock")
b.add_conditional_edges("inspect_stock",
    lambda s: "review" if 0 < s["qty"] <= s["available"] else "reject")
b.add_conditional_edges("review", lambda s: "reserve" if s["approved"] else "reject")
b.add_edge("reserve", END)
b.add_edge("reject", END)
g = b.compile(checkpointer=InMemorySaver())

for key, qty, approval in [("a", 2, True), ("b", 1, False), ("c", 9, None)]:
    cfg = {"configurable": {"thread_id": key}}
    state = g.invoke({"order_id": key, "sku": "A7", "qty": qty,
                      "available": 0, "approved": False, "status": "new"}, cfg)
    if approval is not None:
        assert state["__interrupt__"][0].value["available"] == 8
        state = g.invoke(Command(resume=approval), cfg)
    assert state["status"] == ("reserved" if key == "a" else "rejected")
    print(key, state["status"])
assert len(reads) == 3 and ledger == {"a": ("A7", 2)}
