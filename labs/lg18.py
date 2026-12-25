import warnings
from typing import Annotated, TypedDict

from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, create_react_agent, tools_condition


@tool
def stock(sku: str) -> str:
    """Return units for a SKU."""
    return {"A7": "8", "B2": "3"}[sku]


@tool
def boom(sku: str) -> str:
    """Always fail so ToolNode can wrap the exception."""
    raise ValueError(f"warehouse offline for {sku}")


class Local(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


def ask(sku: str, key: str):
    return {"name": "stock", "args": {"sku": sku}, "id": key}


question = HumanMessage(content="A7?")
request = AIMessage(content="", tool_calls=[ask("A7", "a")])
done = AIMessage(content="8 units")

# --- tools_condition: route on last AIMessage.tool_calls ---
assert tools_condition({"messages": [question, request]}) == "tools"
assert (
    tools_condition(
        {"messages": [question, request, ToolMessage("8", tool_call_id="a"), done]}
    )
    == "__end__"
)

# --- ToolNode error handling (needs a compiled graph so Runtime is injected) ---
fail_builder = StateGraph(State)
fail_builder.add_node("tools", ToolNode([boom], handle_tool_errors=True))
fail_builder.add_edge(START, "tools")
fail_builder.add_edge("tools", END)
fail_graph = fail_builder.compile()
err_state = fail_graph.invoke(
    {
        "messages": [
            AIMessage(
                content="",
                tool_calls=[{"name": "boom", "args": {"sku": "A7"}, "id": "e1"}],
            )
        ]
    }
)
err_msg = err_state["messages"][-1]
assert isinstance(err_msg, ToolMessage)
assert err_msg.status == "error" and err_msg.tool_call_id == "e1"
assert "warehouse offline" in err_msg.content

# --- Hand-built ReAct loop: agent ↔ tools via tools_condition ---
model = Local(responses=[request, done])


def agent(state: State) -> dict:
    return {"messages": [model.invoke(state["messages"])]}


builder = StateGraph(State)
builder.add_node("agent", agent)
builder.add_node("tools", ToolNode([stock]))
builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")
hand = builder.compile()
hand_msgs = hand.invoke({"messages": [question]})["messages"]
assert [m.type for m in hand_msgs] == ["human", "ai", "tool", "ai"]
assert (hand_msgs[2].tool_call_id, hand_msgs[2].content) == ("a", "8")

# --- create_react_agent factory (deprecated import path; still the prebuilt build) ---
model2 = Local(responses=[request, done])
with warnings.catch_warnings():
    warnings.simplefilter("ignore", DeprecationWarning)
    react = create_react_agent(model2, tools=[stock])
react_msgs = react.invoke({"messages": [question]})["messages"]
assert [m.type for m in react_msgs] == ["human", "ai", "tool", "ai"]
assert react_msgs[2].content == "8"

print(
    tools_condition({"messages": [request]}),
    err_msg.status,
    [(m.type, getattr(m, "content", "")) for m in hand_msgs],
)
