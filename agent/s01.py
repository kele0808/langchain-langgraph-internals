from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool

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
messages = [HumanMessage(content="A7?")]
turn = 0
while True:
    reply = script[turn]
    turn += 1
    messages.append(reply)
    if not reply.tool_calls:
        break
    for call in reply.tool_calls:
        result = stock.invoke(call["args"])
        messages.append(ToolMessage(
            content=result, name=call["name"], tool_call_id=call["id"]
        ))

assert [m.type for m in messages] == ["human", "ai", "tool", "ai"]
assert messages[2].tool_call_id == "c1" and messages[2].content == "8"
print(turn, [(m.type, m.content) for m in messages])
