# Debugging and versions

<a href="https://kele-1.gitbook.io/kele-docs/debugging" class="button secondary">简体中文</a>

## Set up

Run from the repository root with Python 3.12 and assertions enabled. Dependency installation requires a connection. The labs use local data and need no model credentials. Disable external tracing if your shell enables it globally. `scripts/check.py` runs every lab trace concurrently and compares stdout to each chapter’s fenced text block under “Observed calls and output”—run it locally after changing outputs or breakpoint sets.

When several git worktrees share one machine, one shared venv is fine; `source .venv/bin/activate` from the worktree root before `python labs/...` and `python scripts/check.py`, so paths do not point at another checkout.

```bash
git clone https://github.com/kele0808/langchain-langgraph-internals.git
cd langchain-langgraph-internals
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
export LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false
python labs/lc01.py
python scripts/trace_lab.py lc01
```

On Windows PowerShell use the following setup commands.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:LANGSMITH_TRACING = "false"
$env:LANGCHAIN_TRACING_V2 = "false"
python scripts/trace_lab.py lc01
```

## Your first breakpoint

```bash
python -m pdb labs/lc01.py
```

Enter these debugger commands one at a time. Use `n` for next, `s` to step in, `w` for the stack, `p` to inspect and `q` to quit. The first breakpoint stops after the sequence has been built.

```text
b langchain_core/runnables/base.py:3458
c
p [type(step).__name__ for step in self.steps]
p repr(input)
w
```

Find the loop with `list 3468,3486`, break inside it and watch `i, input_` on each pass. The lab invokes the chain again for printing. For worker threads use a thread-aware debugger with library stepping enabled, or inspect pending writes on the main thread in `after_tick`.

From S04 onward you will break more often in `langgraph/prebuilt/tool_node.py` or `langchain/agents/factory.py`. The first `tools_condition` hit usually sees an `AIMessage` with empty `content`; the second sees a `ToolMessage`. If history looks complete inside `model_node` but tools never run, check whether the condition reads only `messages[-1]`.

## Reading a trace

`scripts/points.json` stores the target functions, permanent source links and local breakpoints. Python 3.12’s `sys.monitoring` observes the main and worker threads in the interpreter. The script prints lab output first and then summarizes functions in first-entry order. Numbers do not encode call depth. An Extra row marks a function that did not run.

| Column | Event | Interpretation |
| --- | --- | --- |
| `starts` | `PY_START` | Execution of the function body begins. Creating a generator without iterating it adds nothing. |
| `resumes` | `PY_RESUME` | Normal continuation after suspension. Exception injection uses `PY_THROW` and is excluded. |

Check [LC05](langchain/lc05.md). Two pipelines each consume abc. The model’s `_stream` starts twice and resumes after each of three yields per run, six resumptions in all. In [LG12](langgraph/lg12.md) iteration stops at the desired record. Closing the generator adds no start. When a workflow resumes in [S09](agent/s09.md), a node may run from the beginning. Watch the starts column.

```bash
python scripts/compare_stages.py s04 s05
python scripts/trace_lab.py s09
python scripts/check.py
```

The full check compares lab output and counts. First-entry order across threads may vary, so live traces are compared by function. Inspect a debugger stack to establish caller relationships.

When editing docs: `~~~src` blocks must match site-packages byte-for-byte (including `# path Lx-Ly` headers); zh/en link sets and fenced blocks must align; application walkthroughs should cover the same mechanisms without requiring equal length. Change breakpoint table anchor text only—do not alter the commit segment in permanent GitHub links.

## Source snapshots

| PyPI package | Version | GitHub |
| --- | --- | --- |
| langchain | 1.7.0 | [10e4924](https://github.com/langchain-ai/langchain/tree/10e49245bf80fac129416d3857e21cc03abd7db8/libs/langchain_v1) |
| langchain-core | 1.9.5 | [7f78534](https://github.com/langchain-ai/langchain/tree/7f785342578c8a3b0353fdf2fa25438c57c8f84c/libs/core) |
| langgraph | 1.3.5 | [452cf7c](https://github.com/langchain-ai/langgraph/tree/452cf7cd7941c826eac700af27374650198dca13/libs/langgraph) |
| langgraph-prebuilt | 1.2.0 | [452cf7c](https://github.com/langchain-ai/langgraph/tree/452cf7cd7941c826eac700af27374650198dca13/libs/prebuilt) |
| langgraph-checkpoint | 4.4.1 | [af4c305](https://github.com/langchain-ai/langgraph/tree/af4c30515ad5aca88394c1845cf81a5245355b84/libs/checkpoint) |

Packages in one monorepo can ship independently. Match the package and commit before comparing implementation details. Private methods are reading aids. Use public APIs in application code, and recheck the tests and types before moving breakpoints to another release.

## Official references

- [Models](https://docs.langchain.com/oss/python/langchain/models) · [Agents](https://docs.langchain.com/oss/python/langchain/agents) · [Structured output](https://docs.langchain.com/oss/python/langchain/structured-output)
- [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api) · [Pregel](https://docs.langchain.com/oss/python/langgraph/pregel) · [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) · [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [Python API reference](https://reference.langchain.com/python/) · [GitBook Git Sync](https://gitbook.com/docs/getting-started/git-sync)

Official guides evolve. Reproduce this edition against the versions above.
