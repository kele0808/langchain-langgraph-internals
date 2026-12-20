# LangChain × LangGraph Internals

<a href="https://kele-1.gitbook.io/kele-docs" class="button secondary">简体中文</a>

**From a single invoke to the Pregel scheduler** · Python 3.12

Follow an order for two units through a real agent and a resumable graph. Find out why an empty model reply can trigger work, which component calls Python, and what must survive while a human decides.

[Start at the timeline](timeline.md) · [First stage](agent/s01.md) · [Setup](debugging.md) · [Capstone](langgraph/lg13.md)

## First run

Basic familiarity with Python functions, classes and dictionaries is sufficient to begin. For generators, distinguish creation from iteration. For decorators, inspect the object created at definition time before tracing invocation.

```bash
git clone https://github.com/kele0808/langchain-langgraph-internals.git
cd langchain-langgraph-internals
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/trace_lab.py s01
```

The [debugging guide](debugging.md) covers Windows and local breakpoints. The framework runs against scripted replies without an API key. The experiments test orchestration and data flow. Provider behavior and production storage require separate tests.

## The main path

Follow the ten [timeline](timeline.md) stages. Each stage adds one mechanism: a hand-written loop, tool binding, message merge, graph scheduling, factory assembly, several calls, the failure boundary, middleware, an approval interrupt, then order approval. After S02 read [LC09](langchain/lc09.md). After S03 read [LG03](langgraph/lg03.md). After S05 read [LC11](langchain/lc11.md).

## A first chain

LangChain supplies prompts, model interfaces, tools and agents. The LangChain Expression Language (LCEL) composes operations. LangGraph runs stateful workflows, including the graph built by `create_agent`. Start by inspecting each input and output.

Run this in a Python shell after setup.

```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.output_parsers import StrOutputParser

prompt = ChatPromptTemplate.from_template("Stock for {sku}?")
model = FakeListChatModel(responses=["8"])
parser = StrOutputParser()
chain = prompt | model | parser

question = {"sku": "A7"}
value = prompt.invoke(question)
message = model.invoke(value)
assert value.to_messages()[0].content == "Stock for A7?"
assert message.content == "8"
assert parser.invoke(message) == chain.invoke(question) == "8"
```

| Boundary | Type | Information |
| --- | --- | --- |
| `question` | dict | Input variable |
| `value` | ChatPromptValue | User role and rendered text |
| `message` | AIMessage | Structured model reply |
| `parser.invoke(message)` | str | Text only |

Change A7 to B2. The prompt changes but the scripted answer remains eight. LC10 makes retrieval depend on SKU and LC11 introduces model-requested tools. LC01 first explains how the two pipe operators build the chain.

## Deep dives · LangChain

| Path | Chapters | Checkpoint |
| --- | --- | --- |
| Composition | [LC01](langchain/lc01.md) → [LC02](langchain/lc02.md) → [LC03](langchain/lc03.md) | Trace the input to each step. |
| Invocation | [LC04](langchain/lc04.md) → [LC05](langchain/lc05.md) → [LC06](langchain/lc06.md) → [LC07](langchain/lc07.md) | Find buffering and duplicate effects. |
| Data | [LC08](langchain/lc08.md) → [LC09](langchain/lc09.md) → [LC10](langchain/lc10.md) | Separate schema, identity and evidence. |
| Agents | [LC11](langchain/lc11.md) → [LC12](langchain/lc12.md) → [LC13](langchain/lc13.md) | Explain the next model turn. |

## Deep dives · LangGraph

| Path | Chapters | Checkpoint |
| --- | --- | --- |
| State | [LG01](langgraph/lg01.md) → [LG02](langgraph/lg02.md) → [LG03](langgraph/lg03.md) → [LG04](langgraph/lg04.md) | Predict merge and routing outcomes. |
| Execution | [LG05](langgraph/lg05.md) → [LG06](langgraph/lg06.md) → [LG07](langgraph/lg07.md) | Reconstruct each visible state. |
| Recovery | [LG08](langgraph/lg08.md) → [LG09](langgraph/lg09.md) → [LG10](langgraph/lg10.md) | Predict which function runs again. |
| Integration | [LG11](langgraph/lg11.md) → [LG12](langgraph/lg12.md) → [LG13](langgraph/lg13.md) | Build an auditable approval flow. |

## Connecting the projects

```text
                create_agent(...)
                       │ compile
                       ▼
              CompiledStateGraph
                       │ invoke
                       ▼
                Pregel scheduler
                       │
     ┌─────────────────▼────────────────┐
     │ model → AIMessage → route        │
     │   ▲                   │          │
     │   └── ToolMessage ← tools        │
     └──────────────────────────────────┘
                │ no pending calls
                ▼
            final state
```

At S05, follow messages. Revisit LC11 after LG05 and place each change in a scheduler step. S09 and LG13 both pause for approval. Routing drives the second model invocation. Recovery drives the second entry into review.

## A repeatable method

1. Predict the value and number of effects.
2. Run the lab and trace, then choose two breakpoints.
3. Track the exact line where the representation changes.
4. Change one condition and update the assertions before comparing with the answer.

Each chapter links to pinned source ranges. The [version map and references](debugging.md) connect five separately released packages.
