from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from typing import TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command, interrupt
from langchain_core.utils.function_calling import convert_to_openai_tool

inventory = {"A7": 8}
orders = {}
reviews = []


reads = []


@tool
def stock(sku: str) -> str:
    """Return the number of units for this SKU."""
    reads.append(sku)
    return str(inventory[sku])


class Local(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        assert [t.name for t in tools] == ["stock"]
        schemas = [convert_to_openai_tool(item) for item in tools]
        assert [item["function"]["name"] for item in schemas] == ["stock"]
        return self.bind(tools=schemas, **kwargs)


class Order(TypedDict, total=False):
    key: str
    quantity: int
    quoted: int
    accepted: bool
    outcome: str


def quote(state):
    call = {"name": "stock", "args": {"sku": "A7"}, "id": "lookup"}
    model = Local(responses=[AIMessage(content="", tool_calls=[call]),
                             AIMessage(content="done")])
    agent = create_agent(model, tools=[stock])
    messages = agent.invoke({"messages": [HumanMessage(content="A7?")]})["messages"]
    receipt, = [m for m in messages if m.type == "tool" and m.tool_call_id == call["id"]]
    assert receipt.status == "success"
    return {"quoted": int(receipt.content)}


def review(state):
    reviews.append(state["key"])
    answer = interrupt((state["key"], state["quantity"], state["quoted"]))
    return {"accepted": answer is True}


def commit(state):
    key, qty = state["key"], state["quantity"]
    if not state["accepted"]:
        return {"outcome": "declined"}
    if key in orders:
        if orders[key] != qty:
            raise ValueError("conflicting order")
        return {"outcome": "replayed"}
    if not 0 < qty <= inventory["A7"]:
        return {"outcome": "unavailable"}
    orders[key] = qty
    inventory["A7"] -= qty
    return {"outcome": "reserved"}


builder = StateGraph(Order)
builder.add_sequence([quote, review, commit])
builder.add_edge(START, "quote")
builder.add_edge("commit", END)
graph = builder.compile(checkpointer=InMemorySaver())
cases = [("first", 2, True, "reserved"), ("second", 7, True, "unavailable"),
         ("third", 1, False, "declined")]
for key, qty, _, _ in cases:
    cfg = {"configurable": {"thread_id": key}}
    paused = graph.invoke({"key": key, "quantity": qty}, cfg)
    assert paused["__interrupt__"][0].value == (key, qty, 8)

assert not orders
for key, _, decision, expected in cases:
    cfg = {"configurable": {"thread_id": key}}
    state = graph.invoke(Command(resume=decision), cfg)
    assert state["outcome"] == expected
    print(key, state["quoted"], expected, inventory["A7"])

assert commit({"key": "first", "quantity": 2, "accepted": True})["outcome"] == "replayed"
assert orders == {"first": 2} and inventory == {"A7": 6}
assert len(reads) == 3 and len(reviews) == 6
print("queries", len(reads), "review entries", len(reviews))
