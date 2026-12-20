from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool

seen = []

class Script(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        schemas = [convert_to_openai_tool(item) for item in tools]
        return self.bind(tools=schemas, **kwargs)

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        names = [item["function"]["name"] for item in kwargs.get("tools", [])]
        seen.append(names)
        return super()._generate(messages, stop=stop, run_manager=run_manager, **kwargs)

@tool
def stock(sku: str) -> str:
    """Read stock."""
    return {"A7": "8"}[sku]

plain = FakeMessagesListChatModel(responses=[AIMessage(content="unused")])
try:
    plain.bind_tools([stock])
    raise AssertionError("bind_tools should stay unimplemented")
except NotImplementedError:
    missing = "NotImplementedError"

script = [
    AIMessage(content="", tool_calls=[
        {"id": "c1", "name": "stock", "args": {"sku": "A7"}}
    ]),
    AIMessage(content="8 units"),
]
model = Script(responses=script)
bound = model.bind_tools([stock])
messages = [HumanMessage(content="A7?")]
while True:
    reply = bound.invoke(messages)
    messages.append(reply)
    if not reply.tool_calls:
        break
    for call in reply.tool_calls:
        result = stock.invoke(call["args"])
        messages.append(ToolMessage(
            content=result, name=call["name"], tool_call_id=call["id"]
        ))

assert missing == "NotImplementedError"
assert seen == [["stock"], ["stock"]]
assert [m.type for m in messages] == ["human", "ai", "tool", "ai"]
print(missing, seen, messages[-1].content)
