# LangChain × LangGraph 源码精读

<a href="https://kele-1.gitbook.io/kele-docs/en" class="button secondary">English</a>

**从一次 invoke 到 Pregel 调度器** · Python 3.12

顾客要买两件 A7，工具查到八件库存。模型为什么先回一条空消息？谁决定执行查库存的 Python 函数？等人审批的过程中程序可以退出吗？审批通过后，已经查过的库存还会再查一次吗？

[从时间线开始](timeline.md) · [第一站](agent/s01.md) · [安装与调试](debugging.md) · [直接看结课项目](langgraph/lg13.md)

## 先跑一章

建议先掌握 Python 的函数、字典和类。遇到生成器时记住，调用生成器函数只拿到迭代器，向它取值才会向前执行。遇到装饰器时分两遍读，定义时看它返回什么对象，执行时看这个对象的入口。

```bash
git clone https://github.com/kele0808/langchain-langgraph-internals.git
cd langchain-langgraph-internals
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/trace_lab.py s01
```

Windows 环境和断点操作见[调试指南](debugging.md)。实验使用本地脚本提供模型回复，运行真实的框架代码。安装后无需 API Key。模型行为、服务商兼容性和生产数据库不在这些实验的验证范围内。

## 主线

先走[时间线](timeline.md)的十站。每一站只增加一个机制：手写循环、绑定工具、消息合并、图调度、工厂组装、多调用、失败边界、中间件、审批中断，最后是订单审批。读完 S02 再读 [LC09](langchain/lc09.md)，读完 S03 再读 [LG03](langgraph/lg03.md)，读完 S05 再读 [LC11](langchain/lc11.md)。

## 从一条能运行的链开始

LangChain 提供消息、提示模板、模型、工具和智能体等组件。只想把一段输入依次交给几个组件，可以用 LangChain Expression Language（LCEL）组合。LangGraph 负责有状态的执行流程，适合需要循环、分支或暂停的任务。LangChain 的 `create_agent` 自己就使用了 LangGraph。一开始只需要认识输入和输出。

完成安装后，在 Python 解释器里试试下面的代码。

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

| 观察点 | Python 类型 | 保留了什么 |
| --- | --- | --- |
| `question` | dict | 可替换的 SKU |
| `value` | ChatPromptValue | 问题文本和人类角色 |
| `message` | AIMessage | 模型消息 |
| `parser.invoke(message)` | str | 字符串 8 |

试把 A7 改成 B2。提示会变化，回复仍为 8，因为模型脚本中只有一个答案。到 LC10 再让不同 SKU 决定检索结果，LC11 则由模型发起工具请求。要理解管道本身，先去 LC01 看 Python 如何处理两个竖线运算符。

## 深读 · LangChain

| 路线 | 章节 | 完成标准 |
| --- | --- | --- |
| 组合 | [LC01](langchain/lc01.md) → [LC02](langchain/lc02.md) → [LC03](langchain/lc03.md) | 能逐步写出每一层输入。 |
| 调用 | [LC04](langchain/lc04.md) → [LC05](langchain/lc05.md) → [LC06](langchain/lc06.md) → [LC07](langchain/lc07.md) | 能定位首块延迟和重复写入。 |
| 数据 | [LC08](langchain/lc08.md) → [LC09](langchain/lc09.md) → [LC10](langchain/lc10.md) | 能区分结构、关联 ID 和证据。 |
| 智能体 | [LC11](langchain/lc11.md) → [LC12](langchain/lc12.md) → [LC13](langchain/lc13.md) | 能解释为何模型被再次调用。 |

## 深读 · LangGraph

| 路线 | 章节 | 完成标准 |
| --- | --- | --- |
| 状态 | [LG01](langgraph/lg01.md) → [LG02](langgraph/lg02.md) → [LG03](langgraph/lg03.md) → [LG04](langgraph/lg04.md) | 能预测并发写入和分支。 |
| 执行 | [LG05](langgraph/lg05.md) → [LG06](langgraph/lg06.md) → [LG07](langgraph/lg07.md) | 能逐轮还原可见状态。 |
| 恢复 | [LG08](langgraph/lg08.md) → [LG09](langgraph/lg09.md) → [LG10](langgraph/lg10.md) | 能判断哪个函数会再次进入。 |
| 组合与实战 | [LG11](langgraph/lg11.md) → [LG12](langgraph/lg12.md) → [LG13](langgraph/lg13.md) | 能设计可恢复、可核对的审批。 |

## 两套源码怎样相遇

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

时间线走到 S05 时，先盯住 messages 列表。读完 LG05 再回 LC11，把每次列表变化标到对应的调度步骤上。S09 和 LG13 都在审批处暂停。内层模型的第二次调用由路由驱动，外层审批节点的第二次进入由恢复机制驱动。

## 源码阅读习惯

1. 先遮住实测结果，写下返回值和副作用次数。
2. 运行实验，再运行追踪脚本。从首次进入顺序里挑两个函数下断点。
3. 记录输入、局部变量和返回值。看清对象在哪一行改变形态。
4. 修改章末练习要求的一个条件，调整断言，保留失败现场。

本书基于固定版本编写。每章链接直接指向 GitHub 提交和函数范围。[版本表和官方资料](debugging.md)列出了五个包的对应关系。
