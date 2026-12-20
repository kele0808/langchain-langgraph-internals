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

读到具体函数时，用各章「断点地图」里的永久链接跳到固定 commit。先完成本页的路线选择，再进入[时间线](timeline.md)或[LC01](langchain/lc01.md)。
