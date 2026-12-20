# LangChain × LangGraph 源码精读

<a href="https://kele-1.gitbook.io/kele-docs/en" class="button secondary">English</a>

**从一次 invoke 到 Pregel 调度器** · Python 3.12

顾客要买两件 A7，工具查到八件库存。模型为什么先回一条空消息？谁决定执行查库存的 Python 函数？等人审批的过程中程序可以退出吗？审批通过后，已经查过的库存还会再查一次吗？

[架构总览](architecture.md) · [默认从 S01 建立直觉](agent/s01.md) · [或从 LC01 读源码](langchain/lc01.md) · [附录 · 安装与调试](debugging.md)

## 默认阅读路线

1. [S01](agent/s01.md) → [S05](agent/s05.md)：应用线，先跑通工具循环与 `create_agent`
2. [LC01](langchain/lc01.md) → [LC16](langchain/lc16.md)：Runnable、工具与智能体建图
3. [LG01](langgraph/lg01.md) → [LG18](langgraph/lg18.md)：状态、Pregel、检查点、interrupt 与 ReAct 预置图
4. [S06](agent/s06.md) → [S10](agent/s10.md)，并以 [LG13](langgraph/lg13.md) 收束

Agent 线负责「怎么拼」；LC / LG 线负责「内部怎么实现」。重叠章节用文内对照链接跳转，避免把同一机制读两遍却分不清视角。完整对照表见[时间线](timeline.md)。

## 先跑一章

建议先掌握 Python 的函数、字典和类。遇到生成器时记住，调用生成器函数只拿到迭代器，向它取值才会向前执行。遇到装饰器时分两遍读，定义时看它返回什么对象，执行时看这个对象的入口。

```bash
git clone https://github.com/kele0808/langchain-langgraph-internals.git
cd langchain-langgraph-internals
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/trace_lab.py lc01
```

Windows 环境和断点操作见[调试指南](debugging.md)。实验使用本地脚本提供模型回复，运行真实的框架代码。安装后无需 API Key。模型行为、服务商兼容性和生产数据库不在这些实验的验证范围内。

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

## 第一部分 · LangChain

| 路线 | 章节 | 完成标准 |
| --- | --- | --- |
| 组合 | [LC01](langchain/lc01.md) → [LC02](langchain/lc02.md) → [LC03](langchain/lc03.md) | 能逐步写出每一层输入。 |
| 调用 | [LC04](langchain/lc04.md) → [LC05](langchain/lc05.md) → [LC06](langchain/lc06.md) → [LC07](langchain/lc07.md) | 能定位首块延迟和重复写入。 |
| 数据 | [LC08](langchain/lc08.md) → [LC09](langchain/lc09.md) → [LC10](langchain/lc10.md) | 能区分结构、关联 ID 和证据。 |
| 智能体 | [LC11](langchain/lc11.md) → [LC16](langchain/lc16.md) | 能解释建图节点与工具循环。 |
| 协议加深 | [LC14](langchain/lc14.md) → [LC15](langchain/lc15.md) | 能跟踪配置、分支与回退。 |

## 第二部分 · LangGraph

| 路线 | 章节 | 完成标准 |
| --- | --- | --- |
| 状态 | [LG01](langgraph/lg01.md) → [LG02](langgraph/lg02.md) → [LG03](langgraph/lg03.md) → [LG04](langgraph/lg04.md) | 能预测并发写入和分支。 |
| 执行 | [LG05](langgraph/lg05.md) → [LG07](langgraph/lg07.md) · [LG14](langgraph/lg14.md) → [LG15](langgraph/lg15.md) | 能还原通道与主循环。 |
| 恢复 | [LG08](langgraph/lg08.md) → [LG10](langgraph/lg10.md) · [LG16](langgraph/lg16.md) → [LG17](langgraph/lg17.md) | 能判断检查点与 resume。 |
| 组合与实战 | [LG11](langgraph/lg11.md) → [LG13](langgraph/lg13.md) | 能设计可恢复、可核对的审批。 |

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

第一次读到 LC11 只盯住 messages 列表。读完 LG05 / LG15 再回 LC11 / LC16，把每次列表变化标到对应的调度步骤上。最后到 LG13，在外层审批节点处暂停。你会发现内层模型的第二次调用和外层审批节点的第二次进入，分别由路由和恢复机制驱动。

## 源码阅读习惯

1. 先遮住实测结果，写下返回值和副作用次数。
2. 运行实验，再运行追踪脚本。从首次进入顺序里挑两个函数下断点。
3. 记录输入、局部变量和返回值。看清对象在哪一行改变形态。对照章内「源码摘录」。
4. 修改章末练习要求的一个条件，调整断言，保留失败现场。

本书基于固定版本编写。每章链接直接指向 GitHub 提交和函数范围。[版本表和官方资料](debugging.md)列出了五个包的对应关系。
