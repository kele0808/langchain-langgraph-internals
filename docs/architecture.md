# 架构总览与源码地图

<a href="https://kele-1.gitbook.io/kele-docs/en/architecture" class="button secondary">English</a>

先认包，再认一次 `invoke` 穿过的模块。版本与 commit 见[附录 · 调试与版本](debugging.md)。

## 默认阅读路线

1. **建立直觉**：[S01](agent/s01.md) → [S05](agent/s05.md)（应用线，遇机制再跳源码章）
2. **LangChain 源码线**：[LC01](langchain/lc01.md) → [LC16](langchain/lc16.md)
3. **LangGraph 源码线**：[LG01](langgraph/lg01.md) → [LG17](langgraph/lg17.md)
4. **综合**：[S06](agent/s06.md) → [S10](agent/s10.md)，并以 [LG13](langgraph/lg13.md) 收束

Agent 线回答「怎么拼出可运行智能体」；LC / LG 线回答「框架内部如何实现」。重叠机制以源码章为准，应用章用对照链接跳转。

## 包结构

| 包 | 你常进的目录 | 负责什么 |
| --- | --- | --- |
| `langchain_core` | `runnables/`、`language_models/`、`tools/`、`prompts/` | Runnable 协议、模型与工具抽象 |
| `langchain` | `agents/factory.py`、`agents/middleware/` | `create_agent` 建图与中间件 |
| `langgraph` | `graph/`、`pregel/`、`channels/`、`types.py` | StateGraph 编译、Pregel 调度、通道、interrupt |
| `langgraph-checkpoint` | `checkpoint/base/`、`checkpoint/memory/` | Checkpoint 结构与 saver |
| `langgraph-prebuilt` | `prebuilt/tool_node.py` | `ToolNode`、`ToolRuntime` |

## 一次 invoke 的主调用链

### LCEL 管道

```text
RunnableSequence.invoke
  ├─ ensure_config / patch_config
  ├─ callback_manager.on_chain_start
  └─ for step in steps:
       step.invoke(input_, child_config)
```

### create_agent

```text
create_agent(...)
  ├─ register model / tools / middleware hook nodes
  └─ graph.compile(...) → CompiledStateGraph
        └─ Pregel.invoke / stream
             └─ model_node → tools → model_node → ...
```

### StateGraph / Pregel

```text
StateGraph.compile
  └─ Pregel.stream
       while PregelLoop.tick():
         prepare_next_tasks  (PULL / PUSH)
         PregelRunner.tick
         apply_writes / after_tick
         checkpointer.put  (per durability)
```

## 三条线如何叠在一起

顾客一句「A7 还有几件？」在代码里会同时经过三类对象，别把它们混成一层 API。

**LangChain（`langchain_core`）**负责把「可调用单元」说清楚：`RunnableSequence.invoke` 按步传递 Python 值；`assign` / `RunnableParallel` 决定 dict 何时分叉、何时合并；聊天模型把 `list[BaseMessage]` 收成 `PromptValue` 再进适配器。应用章 S01 的手写循环在这里落地——消息形状见 [LC09](langchain/lc09.md)，绑定与回退见 [LC15](langchain/lc15.md)。

**LangGraph（`langgraph`）**把「一步里谁跑、谁看得见状态」制度化：`PregelLoop.tick` 选定超步任务，节点写入在 `after_tick` 才进通道；`Send` 与 `branch:to:` 是两套调度词汇，静态边与 `Command.goto` 可以并存（[LG04](langgraph/lg04.md)）。中断与恢复改的是 checkpoint 与 `scratchpad`（[LG09](langgraph/lg09.md)），不是简单 try/except。

**Agent 工厂（`langchain.agents`）**在编译期往图里塞节点：模型节点本质仍是 Runnable，工具节点把 `tool_calls` 摊成任务。S05 与 S04 输出相同四条消息，差别在于条件边和 `ToolNode` 是否手写——对照 [LC16](langchain/lc16.md) 与 [LG06](langgraph/lg06.md) 的 `prepare_next_tasks`。

调试时先答四个问题：**构造期还是 invoke 期？** 管道上的 `|` 不会执行步骤。**`kwargs` 能到第几步？** LC01 规则里只有第一步吃外部关键字。**超步内还是 `after_tick` 之后？** 同超步并发读互不可见（[LG05](langgraph/lg05.md)）。**Channel 还是 dict？** 冲突与空读语义在 [LG14](langgraph/lg14.md) 用对象 API 练过。

读到具体函数时，用各章「断点地图」永久链接跳到固定 commit；`python scripts/check.py` 保证 `~~~src` 与 site-packages 一致。先选路线，再进[时间线](timeline.md)或 [LC01](langchain/lc01.md)。
