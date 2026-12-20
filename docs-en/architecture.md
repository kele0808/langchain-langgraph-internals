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

## How the three tracks stack

One customer question touches three kinds of objects in code. Keep the layers separate.

**LangChain (`langchain_core`)** defines callable units: `RunnableSequence.invoke` threads plain Python values; `assign` and `RunnableParallel` decide when dicts fork or merge; chat models fold `list[BaseMessage]` into `PromptValue` before an adapter runs. The hand-built loop in S01 lives here—message shapes in [LC09](langchain/lc09.md), binding and fallbacks in [LC15](langchain/lc15.md).

**LangGraph (`langgraph`)** schedules work and visibility per superstep: `PregelLoop.tick` picks tasks, and node writes land in channels only after `after_tick`. `Send` and `branch:to:` are different scheduling verbs; static edges can coexist with `Command.goto` ([LG04](langgraph/lg04.md)). Interrupts change checkpoints and scratchpads ([LG09](langgraph/lg09.md)), not a simple try/except around nodes.

**The agent factory (`langchain.agents`)** registers nodes at compile time. Model nodes remain Runnables; tool nodes expand `tool_calls` into tasks. S05 matches S04’s four messages because the factory recreated conditional edges and `ToolNode`—compare [LC16](langchain/lc16.md) with `prepare_next_tasks` in [LG06](langgraph/lg06.md).

When debugging, ask four questions: **construction or invoke?** Pipes do not run steps. **Which step gets `**kwargs`?** Under LC01 only step zero does. **Inside a superstep or after `after_tick`?** Peer writes stay invisible in one superstep ([LG05](langgraph/lg05.md)). **Channel or dict?** Practice object semantics in [LG14](langgraph/lg14.md).

Use permanent links in each breakpoint table; `python scripts/check.py` keeps `~~~src` byte-identical to site-packages. Pick a route, then [timeline](timeline.md) or [LC01](langchain/lc01.md).
