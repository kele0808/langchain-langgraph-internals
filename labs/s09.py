from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from langchain_core.utils.function_calling import convert_to_openai_tool


reads = []


@tool
def stock(sku: str) -> str:
    """Return the number of units for this SKU."""
    reads.append(sku)
    return {"A7": "8", "B2": "3"}[sku]


class Local(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        assert [t.name for t in tools] == ["stock"]
        schemas = [convert_to_openai_tool(item) for item in tools]
        assert [item["function"]["name"] for item in schemas] == ["stock"]
        return self.bind(tools=schemas, **kwargs)


def ask(sku, key):
    return {"name": "stock", "args": {"sku": sku}, "id": key}


question = HumanMessage(content="A7?")
request = AIMessage(content="", tool_calls=[ask("A7", "a")])
done = AIMessage(content="8 units")

for choice in ("reject", "approve"):
    model = Local(responses=[request.model_copy(deep=True), AIMessage(content="done")])
    gate = HumanInTheLoopMiddleware(interrupt_on={"stock": True})
    graph = create_agent(model, tools=[stock], middleware=[gate],
                         checkpointer=InMemorySaver())
    cfg = {"configurable": {"thread_id": choice}}
    paused = graph.invoke({"messages": [question]}, cfg)
    action, = paused["__interrupt__"][0].value["action_requests"]
    assert action["name"] == "stock" and action["args"] == {"sku": "A7"}
    assert reads == []
    decision = {"decisions": [{"type": choice}]}
    result = graph.invoke(Command(resume=decision), cfg)
    answer, = [m for m in result["messages"] if m.type == "tool"]
    assert answer.tool_call_id == "a"
    assert reads == (["A7"] if choice == "approve" else [])
    if choice == "approve":
        assert answer.content == "8"
    print(choice, action["name"], answer.tool_call_id, len(reads))
