# 架构总览与源码地图

<a href="https://kele-1.gitbook.io/kele-docs/en/architecture" class="button secondary">English</a>

本页是进章前的坐标图，不是任何一章的缩写。没有它，应用线与源码线会把同一现象拆到不同包里，你却不知道该先打开哪一层。用法很短：先认包（谁拥有哪一层），再对照下方某棵 `invoke` 树看一次对外调用穿过哪些模块，最后用衔接表跳到首个源码落点——正文机制仍在各章。版本与 commit 见[附录 · 调试与版本](debugging.md)。本书不是 API 大全：每条线都用固定 PyPI 版本里的实现当教材，实验可离线跑，断点地图里的 GitHub 链接锁在同一个 commit 上，避免你对着最新 main 却对不上文中的行号。

源码章写一个机制时，会在流畅叙述里交代七件事，而不是贴标签清单：为什么要单独抽象它（没有它会坏在哪）、谁实现/谁触发/谁消费、真实实现怎么走、发生在构图/编译/运行/恢复的哪一段、边界与失败路径是否回滚已完成副作用、相对替代方案的取舍，以及上下游契约在整条调用链里的位置。自 [LG18](langgraph/lg18.md)、[LC17](langchain/lc17.md) 与 [LG19](langgraph/lg19.md)–[LG22](langgraph/lg22.md) 起按此补强；更早章节会陆续对齐。应用线各章用同一套问题收束到库存/审批场景，但不复述包边界——那是本页的职责。

## 默认阅读路线

1. **建立直觉**：[S01](agent/s01.md) → [S05](agent/s05.md)（应用线，遇机制再跳源码章）
2. **LangChain 源码线**：[LC01](langchain/lc01.md) → [LC17](langchain/lc17.md)
3. **LangGraph 源码线**：[LG01](langgraph/lg01.md) → [LG22](langgraph/lg22.md)
4. **综合**：[S06](agent/s06.md) → [S10](agent/s10.md)，并以 [LG13](langgraph/lg13.md) 收束

Agent 线回答「怎么拼出可运行智能体」；LC / LG 线回答「框架内部如何实现」。重叠机制以源码章为准，应用章用对照链接跳转。

若你已经在业务里用了 `create_agent`，仍建议先跑完 S01–S05：前三站把消息与工具协议拆到你能徒手 assert 的程度，S04–S05 把手写 `StateGraph` 和工厂并排，这样读 LC11/LC16 时你知道「缺的是哪一段注册代码」。纯源码线读者若跳过应用线，遇到 `ToolMessage.tool_call_id` 或 `interrupt` 恢复时容易把「图行为」和「消息形状」混在一起——时间线表里的「对照阅读」列就是为此准备的跳转索引，不必按表顺序通读 LC/LG 全书。

## 包结构

| 包 | 你常进的目录 | 负责什么 |
| --- | --- | --- |
| `langchain_core` | `runnables/`、`language_models/`、`tools/`、`prompts/` | Runnable 协议、模型与工具抽象 |
| `langchain` | `agents/factory.py`、`agents/middleware/` | `create_agent` 建图与中间件 |
| `langgraph` | `graph/`、`pregel/`、`channels/`、`store/`、`func/`、`types.py` | StateGraph 编译、Pregel 调度、通道、Store、Functional API、interrupt |
| `langgraph-checkpoint` | `checkpoint/base/`、`checkpoint/memory/` | Checkpoint 结构与 saver |
| `langgraph-prebuilt` | `prebuilt/tool_node.py`、`prebuilt/chat_agent_executor.py` | `ToolNode`、`tools_condition`、`create_react_agent` |

读包表时只记所有权，不记函数清单：`langchain_core` 拥有消息/工具/模型抽象；`langchain` 拥有 `create_agent` 与 middleware；`langgraph` 拥有编译与 Pregel 调度；`langgraph-checkpoint` 拥有快照形状与 saver；`langgraph-prebuilt` 拥有 `ToolNode` / `tools_condition` / 旧版 `create_react_agent`。跨包排障先问「现象落在哪一层」，再进对应目录下断点。

`langchain_core` 与具体厂商适配器解耦：LC 章从 `Runnable` 与 `BaseChatModel` 起讲，不绑定 OpenAI SDK。`langchain` 包在 v1 里把智能体工厂收敛到 `agents/factory.py`，middleware 与 HITL 挂在同目录。`langgraph` 负责「有状态、可恢复」的执行核：编译产物是 `Pregel`，不是神秘的 runtime 单例；checkpoint 在独立包里，所以读 LG13/LG17 时要同时打开 `langgraph-checkpoint` 与 `types.py` 里的 `interrupt`。预置 `ToolNode` 故意放在 prebuilt：应用线 S04 起用的节点实现与核心调度分离，方便你对照「图编排」和「工具执行」两个断点集。

## 一次 invoke 的主调用链

下面四棵树是导航骨架，不是某一章的调用链抄本。选与你当前入口匹配的一棵，顺着缩进问「下一层还在不在同一包」；需要函数级证据时再跳进章内断点地图。LCEL 树对应管道式 `RunnableSequence`；`create_agent` 树区分构建期注册与运行期多 super-step；`create_react_agent` 树仅作 prebuilt 对照；StateGraph/Pregel 树覆盖手写图与工厂图共用的调度核。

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

### create_react_agent（prebuilt，已 deprecated）

```text
create_react_agent(...)
  ├─ StateGraph: agent + tools (+ optional hooks)
  ├─ should_continue  (v2 may Send fan-out)
  └─ compile → agent ↔ tools loop
       Compare public tools_condition and ToolNode
       See [LG18](langgraph/lg18.md)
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

上面几棵 ASCII 树刻意抽象：`RunnableSequence` 的一次 `invoke` 只在当前进程内顺序执行；`create_agent` 把模型与工具注册成节点后，一次对外 `invoke` 可能跨多个 super-step（模型 → 工具 → 模型），每一次 super-step 里仍可能再调用 `BaseChatModel.invoke` 或 `ToolNode._execute_tool_sync`。读 trace 时「starts 多 ≠ 调用层数深」，见 [调试与版本](debugging.md) 对 `starts`/`resumes` 的说明；S09/S10 恢复工作流时要数的是业务暂停次数与 checkpoint 写入，而不是单独盯 `resumes` 列。

## 应用线与源码线的衔接点

| 你在应用线看到的现象 | 建议首个源码落点 |
| --- | --- |
| 空 `content` 仍有工具请求 | LC04（消息进模型）· LC09（工具 invoke 信封） |
| 图里条件边在模型与工具间来回 | LG04（分支）· [LG18](langgraph/lg18.md)（`tools_condition` / `create_react_agent`） |
| 同 ID 覆盖 ToolMessage | LG03（消息归并） |
| 并行两个 stock 调用 | LG06（PUSH/Send）· LC11（工厂发 Send） |
| `interrupt` 与 `Command(resume=)` | LG08–LG09 · LG17 |
| 审批后库存不一致 | LG13（checkpoint + 外部状态） |
| 回调串线 / run_id 树 | [LC17](langchain/lc17.md)（CallbackManager / contextvars） |
| 跨 thread 长期记忆 | [LG19](langgraph/lg19.md)（BaseStore vs checkpointer） |
| 多 Agent 交接控制权 | [LG20](langgraph/lg20.md)（Command.PARENT / handoff） |
| `@task` 中断不重跑副作用 | [LG21](langgraph/lg21.md)（entrypoint / CachePolicy） |
| 同屏多种 stream_mode | [LG22](langgraph/lg22.md)（updates / messages / custom） |

衔接表只给「现象 → 打开哪一章」，不展开机制正文。读到具体函数时，用各章「断点地图」里的永久链接跳到固定 commit。先完成本页的路线选择，再进入[时间线](timeline.md)或[LC01](langchain/lc01.md)。
