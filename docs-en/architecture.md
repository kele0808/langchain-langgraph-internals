# Architecture map

<a href="https://kele-1.gitbook.io/kele-docs/architecture" class="button secondary">简体中文</a>

Learn the packages first, then follow one `invoke` across modules. Versions and commits live in the [debugging appendix](debugging.md).

## Default reading path

1. **Build intuition**: [S01](agent/s01.md) → [S05](agent/s05.md) (application track; jump to source chapters when a mechanism appears)
2. **LangChain source track**: [LC01](langchain/lc01.md) → [LC16](langchain/lc16.md)
3. **LangGraph source track**: [LG01](langgraph/lg01.md) → [LG17](langgraph/lg17.md)
4. **Synthesis**: [S06](agent/s06.md) → [S10](agent/s10.md), closing with [LG13](langgraph/lg13.md)

The agent track answers how to assemble a working agent. The LC / LG tracks answer how the framework implements it. When topics overlap, treat the source chapter as canonical and use cross-links from the application labs.

## Package map

| Package | Directories you will open | Role |
| --- | --- | --- |
| `langchain_core` | `runnables/`, `language_models/`, `tools/`, `prompts/` | Runnable protocol, model and tool abstractions |
| `langchain` | `agents/factory.py`, `agents/middleware/` | `create_agent` graph build and middleware |
| `langgraph` | `graph/`, `pregel/`, `channels/`, `types.py` | StateGraph compile, Pregel, channels, interrupt |
| `langgraph-checkpoint` | `checkpoint/base/`, `checkpoint/memory/` | Checkpoint shape and savers |
| `langgraph-prebuilt` | `prebuilt/tool_node.py` | `ToolNode`, `ToolRuntime` |

## One invoke across modules

### LCEL pipeline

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

When you need a concrete function, use the permanent links in each chapter's breakpoint table. Pick a route here, then continue with the [timeline](timeline.md) or [LC01](langchain/lc01.md).
