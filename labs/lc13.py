from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langchain_core.utils.function_calling import convert_to_openai_tool

class Stock(BaseModel):
    count: int = Field(ge=0)

class Script(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        schemas = [convert_to_openai_tool(item) for item in tools]
        assert [item["function"]["name"] for item in schemas] == ["Stock"]
        return self.bind(tools=schemas, **kwargs)

def reply(n):
    return AIMessage(content="", tool_calls=[
        {"name": "Stock", "args": {"count": n}, "id": f"call{n}"}
    ])

agent = create_agent(Script(responses=[reply(-1), reply(8)]),
                     response_format=ToolStrategy(Stock))
result = agent.invoke({"messages": [("human", "stock?")]}, {"recursion_limit": 8})
ids = [m.tool_call_id for m in result["messages"] if m.type == "tool"]
assert result["structured_response"] == Stock(count=8)
requests = [c["id"] for m in result["messages"] if m.type == "ai" for c in m.tool_calls]
assert ids == requests == ["call-1", "call8"]
print(ids, result["structured_response"])
