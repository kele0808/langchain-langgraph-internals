from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage


def stock(sku):
    return {"A7": "8", "B2": "3"}[sku]


def ask(sku, key):
    return {"name": "stock", "args": {"sku": sku}, "id": key}


question = HumanMessage(content="A7?")
request = AIMessage(content="", tool_calls=[ask("A7", "a")])
done = AIMessage(content="8 units")

model = FakeMessagesListChatModel(responses=[request, done])
history = [question]
for turn in range(3):
    reply = model.invoke(history)
    history.append(reply)
    if not reply.tool_calls:
        break
    for call in reply.tool_calls:
        value = {"stock": stock}[call["name"]](**call["args"])
        history.append(ToolMessage(content=value, tool_call_id=call["id"]))
else:
    raise RuntimeError("turn budget exhausted")

assert [m.type for m in history] == ["human", "ai", "tool", "ai"]
assert (history[2].tool_call_id, history[2].content) == ("a", "8")
print([(m.type, m.content) for m in history])
