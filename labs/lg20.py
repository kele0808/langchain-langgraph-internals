from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import Command


class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    owner: str
    route: list[str]


def researcher(state: State) -> Command:
    return Command(
        update={
            "messages": [AIMessage(content="facts: A7 has 8")],
            "owner": "writer",
            "route": state["route"] + ["researcher"],
        },
        goto="writer",
        graph=Command.PARENT,
    )


def writer(state: State) -> Command:
    return Command(
        update={
            "messages": [AIMessage(content="draft: stock is 8 units")],
            "owner": "done",
            "route": state["route"] + ["writer"],
        },
        goto=END,
        graph=Command.PARENT,
    )


def make_agent(node_fn, node_name: str):
    builder = StateGraph(State)
    builder.add_node(node_name, node_fn)
    builder.add_edge(START, node_name)
    return builder.compile()


parent = StateGraph(State)
parent.add_node("researcher", make_agent(researcher, "act"))
parent.add_node("writer", make_agent(writer, "act"))
parent.add_edge(START, "researcher")
graph = parent.compile()

out = graph.invoke(
    {"messages": [HumanMessage(content="Write a stock blurb")], "owner": "researcher", "route": []}
)
assert out["owner"] == "done"
assert out["route"] == ["researcher", "writer"]
assert [m.type for m in out["messages"]] == ["human", "ai", "ai"]
assert "8 units" in out["messages"][-1].content

print(out["route"], [(m.type, m.content) for m in out["messages"]])
