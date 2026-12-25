# Architecture map

<a href="https://kele-1.gitbook.io/kele-docs/architecture" class="button secondary">简体中文</a>

This page is the coordinate map before any chapter—not a digest of chapter prose. Without it, the application and source tracks split the same phenomenon across packages and you will not know which layer to open first. Use it briefly: learn package ownership, match your entrypoint to one `invoke` tree below, then jump via the bridging table to the first source chapter—mechanism detail stays in those chapters. Versions and commits live in the [debugging appendix](debugging.md). This book is not an API catalog: each track teaches against pinned PyPI builds, labs run offline, and breakpoint tables link to fixed commits so line numbers stay aligned with the text.

When a source chapter explains a mechanism, the walkthrough folds in seven questions as ordinary engineer prose—not a labeled checklist: why the abstraction exists (what breaks without it), who implements / triggers / consumes it, how the real code works, when it runs in graph-build / compile / runtime / resume, what fails and whether completed side effects roll back, what trade-offs beat the alternatives, and where it sits in the upstream/downstream call chain. [LG18](langgraph/lg18.md), [LC17](langchain/lc17.md), and [LG19](langgraph/lg19.md)–[LG22](langgraph/lg22.md) follow this bar; earlier chapters catch up over time. Application labs reuse the same questions inside inventory / approval scenarios, but they do not redefine package boundaries—that is this page’s job.

## Default reading path

1. **Build intuition**: [S01](agent/s01.md) → [S05](agent/s05.md) (application track; jump to source chapters when a mechanism appears)
2. **LangChain source track**: [LC01](langchain/lc01.md) → [LC17](langchain/lc17.md)
3. **LangGraph source track**: [LG01](langgraph/lg01.md) → [LG22](langgraph/lg22.md)
4. **Synthesis**: [S06](agent/s06.md) → [S10](agent/s10.md), closing with [LG13](langgraph/lg13.md)

The agent track answers how to assemble a working agent. The LC / LG tracks answer how the framework implements it. When topics overlap, treat the source chapter as canonical and use cross-links from the application labs.

If you already ship `create_agent` in production, still run S01–S05 first: the early labs reduce messages and tools to assertions you can write by hand; S04–S05 place a hand-built `StateGraph` beside the factory so LC11/LC16 show which registration code you no longer maintain yourself. Readers who skip the application track often mix graph scheduling with message shape when `tool_call_id` or `interrupt` resume appears—the timeline table’s “Read alongside” column is the index into LC/LG; you do not need to read every source chapter in order.

## Package map

| Package | Directories you will open | Role |
| --- | --- | --- |
| `langchain_core` | `runnables/`, `language_models/`, `tools/`, `prompts/` | Runnable protocol, model and tool abstractions |
| `langchain` | `agents/factory.py`, `agents/middleware/` | `create_agent` graph build and middleware |
| `langgraph` | `graph/`, `pregel/`, `channels/`, `store/`, `func/`, `types.py` | StateGraph compile, Pregel, channels, Store, Functional API, interrupt |
| `langgraph-checkpoint` | `checkpoint/base/`, `checkpoint/memory/` | Checkpoint shape and savers |
| `langgraph-prebuilt` | `prebuilt/tool_node.py`, `prebuilt/chat_agent_executor.py` | `ToolNode`, `tools_condition`, `create_react_agent` |

Read the table for ownership, not a function inventory: `langchain_core` owns message / tool / model abstractions; `langchain` owns `create_agent` and middleware; `langgraph` owns compile and Pregel scheduling; `langgraph-checkpoint` owns snapshot shape and savers; `langgraph-prebuilt` owns `ToolNode` / `tools_condition` / legacy `create_react_agent`. When debugging across packages, ask which layer the symptom lands in, then open that directory.

`langchain_core` stays vendor-neutral: LC chapters start from `Runnable` and `BaseChatModel`, not a specific SDK. The v1 `langchain` package concentrates the agent factory in `agents/factory.py` with middleware alongside. `langgraph` owns stateful, resumable execution: the compiled artifact is `Pregel`, not a hidden singleton; checkpoints live in their own package, so LG13/LG17 pair `langgraph-checkpoint` with `interrupt` in `types.py`. Prebuilt `ToolNode` sits in `langgraph-prebuilt` so S04 onward can breakpoint “graph orchestration” separately from “tool execution.”

## One invoke across modules

The four trees below are navigation skeletons, not copies of any chapter’s call chain. Pick the tree that matches your entrypoint, follow the indent asking whether the next layer is still the same package, and only then jump into a chapter breakpoint table for function-level evidence. The LCEL tree covers `RunnableSequence` pipelines; the `create_agent` tree separates build-time registration from multi-super-step runtime; the `create_react_agent` tree is prebuilt contrast only; the StateGraph/Pregel tree is the shared scheduler for hand-built and factory graphs.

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

### create_react_agent (prebuilt, deprecated)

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

The ASCII trees are intentional abstractions: one `RunnableSequence.invoke` runs in-process in order; one outward `create_agent` `invoke` may span several super-steps (model → tools → model), and each super-step may still call `BaseChatModel.invoke` or `ToolNode._execute_tool_sync`. High `starts` in a trace does not mean deep call nesting—see [Debugging and versions](debugging.md). In S09/S10 count business pauses and checkpoint writes, not the `resumes` column alone.

## Application track ↔ source track

| Phenomenon in an application lab | First source chapters to open |
| --- | --- |
| Empty `content` but tool requests | LC04 · LC09 |
| Conditional edges between model and tools | LG04 (branches) · [LG18](langgraph/lg18.md) (`tools_condition` / `create_react_agent`) |
| Overwriting a `ToolMessage` by id | LG03 |
| Parallel stock calls | LG06 · LC11 |
| `interrupt` and `Command(resume=)` | LG08–LG09 · LG17 |
| Stock inconsistent after approval | LG13 |
| Callback cross-talk / run_id tree | [LC17](langchain/lc17.md) (CallbackManager / contextvars) |
| Cross-thread long-term memory | [LG19](langgraph/lg19.md) (BaseStore vs checkpointer) |
| Multi-agent control handoff | [LG20](langgraph/lg20.md) (Command.PARENT / handoff) |
| `@task` skips side effects on resume | [LG21](langgraph/lg21.md) (entrypoint / CachePolicy) |
| Multiple stream_modes in one run | [LG22](langgraph/lg22.md) (updates / messages / custom) |

The bridging table only maps phenomenon → which chapter to open; it does not expand mechanism prose. When you need a concrete function, use the permanent links in each chapter's breakpoint table. Pick a route here, then continue with the [timeline](timeline.md) or [LC01](langchain/lc01.md).
