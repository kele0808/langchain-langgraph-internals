# LangChain × LangGraph Internals

<a href="https://kele-1.gitbook.io/kele-docs" class="button secondary">简体中文</a>

**From a single invoke to the Pregel scheduler** · Python 3.12

Follow an order for two units through a real agent and a resumable graph. Find out why an empty model reply can trigger work, which component calls Python, and what must survive while a human decides.

[Architecture map](architecture.md) · [Start with S01 for intuition](agent/s01.md) · [Or start with LC01 for source](langchain/lc01.md) · [Appendix · setup](debugging.md)

## Default reading path

1. [S01](agent/s01.md) → [S05](agent/s05.md): application track through the tool loop and `create_agent`
2. [LC01](langchain/lc01.md) → [LC16](langchain/lc16.md): runnables, tools, and agent graph build
3. [LG01](langgraph/lg01.md) → [LG18](langgraph/lg18.md): state, Pregel, checkpoints, interrupt, and the ReAct prebuilt graph
4. [S06](agent/s06.md) → [S10](agent/s10.md), closing with [LG13](langgraph/lg13.md)

The agent track answers how to assemble a working agent. The LC / LG tracks answer how the framework implements it. Overlapping topics use in-page cross-links so the same mechanism is not reread without a clear viewpoint. The full mapping lives on the [timeline](timeline.md).

## First run

Basic familiarity with Python functions, classes and dictionaries is sufficient to begin. For generators, distinguish creation from iteration. For decorators, inspect the object created at definition time before tracing invocation.

```bash
git clone https://github.com/kele0808/langchain-langgraph-internals.git
cd langchain-langgraph-internals
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/trace_lab.py lc01
```

The [debugging guide](debugging.md) covers Windows and local breakpoints. The framework runs against scripted replies without an API key. The experiments test orchestration and data flow. Provider behavior and production storage require separate tests.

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

## Part I · LangChain

| Path | Chapters | Checkpoint |
| --- | --- | --- |
| Composition | [LC01](langchain/lc01.md) → [LC02](langchain/lc02.md) → [LC03](langchain/lc03.md) | Trace the input to each step. |
| Invocation | [LC04](langchain/lc04.md) → [LC05](langchain/lc05.md) → [LC06](langchain/lc06.md) → [LC07](langchain/lc07.md) | Find buffering and duplicate effects. |
| Data | [LC08](langchain/lc08.md) → [LC09](langchain/lc09.md) → [LC10](langchain/lc10.md) | Separate schema, identity and evidence. |
| Agents | [LC11](langchain/lc11.md) → [LC16](langchain/lc16.md) | Explain graph nodes and the tool loop. |
| Protocol depth | [LC14](langchain/lc14.md) → [LC15](langchain/lc15.md) | Trace config, branches and fallbacks. |

## Part II · LangGraph

| Path | Chapters | Checkpoint |
| --- | --- | --- |
| State | [LG01](langgraph/lg01.md) → [LG02](langgraph/lg02.md) → [LG03](langgraph/lg03.md) → [LG04](langgraph/lg04.md) | Predict merge and routing outcomes. |
| Execution | [LG05](langgraph/lg05.md) → [LG07](langgraph/lg07.md) · [LG14](langgraph/lg14.md) → [LG15](langgraph/lg15.md) | Reconstruct channels and the main loop. |
| Recovery | [LG08](langgraph/lg08.md) → [LG10](langgraph/lg10.md) · [LG16](langgraph/lg16.md) → [LG17](langgraph/lg17.md) | Predict checkpoints and resume. |
| Integration | [LG11](langgraph/lg11.md) → [LG13](langgraph/lg13.md) | Build an auditable approval flow. |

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

On the first pass through LC11, follow messages. Revisit after LG05 / LG15 and place each change in a scheduler step beside LC11 / LC16. In LG13 compare the second model invocation with the second entry into review. Routing drives one, recovery drives the other.

## A repeatable method

1. Predict the value and number of effects.
2. Run the lab and trace, then choose two breakpoints.
3. Track the exact line where the representation changes. Compare with the chapter excerpts.
4. Change one condition and update the assertions before comparing with the answer.

Each chapter links to pinned source ranges. The [version map and references](debugging.md) connect five separately released packages.
