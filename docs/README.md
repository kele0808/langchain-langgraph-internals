# LangChain × LangGraph 源码精读

**From a single invoke to the Pregel scheduler** · Python 3.12 · 中文 / English

顾客要买两件 A7，工具查到八件库存。模型为什么先回一条空消息？谁决定执行查库存的 Python 函数？等人审批的过程中程序可以退出吗？审批通过后，已经查过的库存还会再查一次吗？

Follow an order for two units through a real agent and a resumable graph. Find out why an empty model reply can trigger work, which component calls Python, and what must survive while a human decides.

[从时间线开始 · Start](timeline.md) · [第一站 · S01](agent/s01.md) · [安装与调试 · Setup](debugging.md) · [直接看结课项目 · Capstone](langgraph/lg13.md)

## 先跑一章 · First run

建议先掌握 Python 的函数、字典和类。遇到生成器时记住，调用生成器函数只拿到迭代器，向它取值才会向前执行。遇到装饰器时分两遍读，定义时看它返回什么对象，执行时看这个对象的入口。

Basic familiarity with Python functions, classes and dictionaries is sufficient to begin. For generators, distinguish creation from iteration. For decorators, inspect the object created at definition time before tracing invocation.

```bash
git clone https://github.com/kele0808/langchain-langgraph-internals.git
cd langchain-langgraph-internals
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/trace_lab.py s01
```

Windows 环境和断点操作见[调试指南](debugging.md)。实验使用本地脚本提供模型回复，运行真实的框架代码。安装后无需 API Key。模型行为、服务商兼容性和生产数据库不在这些实验的验证范围内。

The [debugging guide](debugging.md) covers Windows and local breakpoints. The framework runs against scripted replies without an API key. The experiments test orchestration and data flow. Provider behavior and production storage require separate tests.

## 从一条能运行的链开始 · A first chain

LangChain 提供消息、提示模板、模型、工具和智能体等组件。只想把一段输入依次交给几个组件，可以用 LangChain Expression Language（LCEL）组合。LangGraph 负责有状态的执行流程，适合需要循环、分支或暂停的任务。LangChain 的 `create_agent` 自己就使用了 LangGraph。一开始只需要认识输入和输出。

LangChain supplies prompts, model interfaces, tools and agents. The LangChain Expression Language (LCEL) composes operations. LangGraph runs stateful workflows, including the graph built by `create_agent`. Start by inspecting each input and output.

完成安装后，在 Python 解释器里试试下面的代码。Run this in a Python shell after setup.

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

| 观察点 / Boundary | Python 类型 / Type | 保留了什么 / Information |
| --- | --- | --- |
| `question` | dict | 可替换的 SKU / Input variable |
| `value` | ChatPromptValue | 问题文本和人类角色 / User role and rendered text |
| `message` | AIMessage | 模型消息 / Structured model reply |
| `parser.invoke(message)` | str | 字符串 8 / Text only |

试把 A7 改成 B2。提示会变化，回复仍为 8，因为模型脚本中只有一个答案。主线从 [S01](agent/s01.md) 的手写循环开始，到 [S05](agent/s05.md) 再进入 `create_agent`。管道、提示词和检索留在 LC01 到 LC10，作为深读。

Change A7 to B2. The prompt changes but the scripted answer remains eight. The main path starts at the hand-written loop in S01 and reaches create_agent in S05. LC01 through LC10 remain as deep dives.

## 第一部分 · LangChain

| 路线 / Path | 章节 / Chapters | 完成标准 / Checkpoint |
| --- | --- | --- |
| 组合 / Composition | [LC01](langchain/lc01.md) → [LC02](langchain/lc02.md) → [LC03](langchain/lc03.md) | 能逐步写出每一层输入。Trace the input to each step. |
| 调用 / Invocation | [LC04](langchain/lc04.md) → [LC05](langchain/lc05.md) → [LC06](langchain/lc06.md) → [LC07](langchain/lc07.md) | 能定位首块延迟和重复写入。Find buffering and duplicate effects. |
| 数据 / Data | [LC08](langchain/lc08.md) → [LC09](langchain/lc09.md) → [LC10](langchain/lc10.md) | 能区分结构、关联 ID 和证据。Separate schema, identity and evidence. |
| 智能体 / Agents | [LC11](langchain/lc11.md) → [LC12](langchain/lc12.md) → [LC13](langchain/lc13.md) | 能解释为何模型被再次调用。Explain the next model turn. |

## 第二部分 · LangGraph

| 路线 / Path | 章节 / Chapters | 完成标准 / Checkpoint |
| --- | --- | --- |
| 状态 / State | [LG01](langgraph/lg01.md) → [LG02](langgraph/lg02.md) → [LG03](langgraph/lg03.md) → [LG04](langgraph/lg04.md) | 能预测并发写入和分支。Predict merge and routing outcomes. |
| 执行 / Execution | [LG05](langgraph/lg05.md) → [LG06](langgraph/lg06.md) → [LG07](langgraph/lg07.md) | 能逐轮还原可见状态。Reconstruct each visible state. |
| 恢复 / Recovery | [LG08](langgraph/lg08.md) → [LG09](langgraph/lg09.md) → [LG10](langgraph/lg10.md) | 能判断哪个函数会再次进入。Predict which function runs again. |
| 组合与实战 / Integration | [LG11](langgraph/lg11.md) → [LG12](langgraph/lg12.md) → [LG13](langgraph/lg13.md) | 能设计可恢复、可核对的审批。Build an auditable approval flow. |

## 两套源码怎样相遇 · Connecting the projects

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

先沿时间线走到 S05，盯住 messages 列表和 `model_node` 的两次进入。读完 LG05 再回 S05，把每次列表变化标到对应的调度步骤上。最后到 S10 和 LG13，在审批处暂停。内层模型的第二次调用由路由驱动，外层审批节点的第二次进入由恢复驱动。

Follow the timeline through S05 and watch the second entry into model_node. Revisit after LG05 and place each message change in a scheduler step. In S10 and LG13, pause at approval. Routing drives the second model call. Recovery drives the second entry into review.

## 源码阅读习惯 · A repeatable method

1. 先遮住实测结果，写下返回值和副作用次数。Predict the value and number of effects.
2. 运行实验，再运行追踪脚本。按首次进入顺序挑两个函数，并核对该函数的 `xN`。Run the lab and trace, then choose two breakpoints and check each call count.
3. 记录输入、局部变量和返回值。看清对象在哪一行改变形态。Track the exact line where the representation changes.
4. 修改章末练习要求的一个条件，调整断言，保留失败现场。Change one condition and update the assertions before comparing with the answer.

本书基于固定版本编写。每章链接直接指向 GitHub 提交和函数范围。[版本表和官方资料](debugging.md)列出了五个包的对应关系。

Each chapter links to pinned source ranges. The [version map and references](debugging.md) connect five separately released packages.
