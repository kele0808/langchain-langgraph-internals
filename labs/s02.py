from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool


@tool
def stock(sku: str) -> str:
    """Return the number of units for this SKU."""
    return {"A7": "8", "B2": "3"}[sku]

schema = convert_to_openai_tool(stock)["function"]
assert schema["parameters"]["required"] == ["sku"]
print(schema["name"], schema["parameters"]["required"])

def ask(sku, key):
    return {"name": "stock", "args": {"sku": sku}, "id": key}


question = HumanMessage(content="A7?")
request = AIMessage(content="", tool_calls=[ask("A7", "a")])
done = AIMessage(content="8 units")

model = FakeMessagesListChatModel(responses=[request, done])
history = [question]
registry = {stock.name: stock}
for turn in range(3):
    reply = model.invoke(history)
    history.append(reply)
    if not reply.tool_calls:
        break
    for call in reply.tool_calls:
        history.append(registry[call["name"]].invoke(call))
else:
    raise RuntimeError("turn budget exhausted")

assert stock.invoke({"sku": "A7"}) == "8"
assert (history[2].tool_call_id, history[2].content) == ("a", "8")
print([(m.type, m.content) for m in history])
