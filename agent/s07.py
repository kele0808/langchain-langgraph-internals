from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool

class Script(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        schemas = [convert_to_openai_tool(item) for item in tools]
        return self.bind(tools=schemas, **kwargs)

@tool
def stock(sku: str) -> str:
    """Read stock."""
    return {"A7": "8"}[sku]

def run(call):
    model = Script(responses=[
        AIMessage(content="", tool_calls=[call]),
        AIMessage(content="noted"),
    ])
    agent = create_agent(model, tools=[stock])
    result = agent.invoke({"messages": [("human", "q")]})
    tool_message = next(m for m in result["messages"] if m.type == "tool")
    return tool_message.status, tool_message.content.splitlines()[0]

unknown = run({"id": "c1", "name": "price", "args": {"sku": "A7"}})
invalid = run({"id": "c2", "name": "stock", "args": {}})
try:
    run({"id": "c3", "name": "stock", "args": {"sku": "B2"}})
    raise AssertionError("a tool body error should leave the graph")
except KeyError as exc:
    body = type(exc).__name__

assert unknown[0] == "error" and "price" in unknown[1]
assert invalid[0] == "error" and "stock" in invalid[1]
assert body == "KeyError"
print(unknown[0], invalid[0], body)
