# 调试与版本 · Debugging and versions

## 把实验跑起来 · Set up

在项目根目录使用 Python 3.12。脚本需要启用 assert，请勿使用 `-O`。安装依赖需要联网，之后的实验使用本地数据。若你有全局 LangSmith 跟踪设置，请先关闭，以便离线调试。

Run from the repository root with Python 3.12 and assertions enabled. Dependency installation requires a connection. The labs use local data and need no model credentials. Disable external tracing if your shell enables it globally.

```bash
git clone https://github.com/kele0808/langchain-langgraph-internals.git
cd langchain-langgraph-internals
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
export LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false
python agent/s01.py
python scripts/trace_lab.py s01
```

Windows PowerShell 下可以替换环境创建和激活命令。On Windows PowerShell use the following setup commands.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:LANGSMITH_TRACING = "false"
$env:LANGCHAIN_TRACING_V2 = "false"
python scripts/trace_lab.py s01
```

## 第一次下断点 · Your first breakpoint

```bash
python -m pdb labs/lc01.py
```

复制下面的命令，逐行输入。断点路径相对 Python 导入目录。`c` 继续运行，`n` 走一行，`s` 进入调用，`w` 查看栈，`p` 求值，`q` 退出。Windows 可用 `python -c "import langchain_core.runnables.base as b; print(b.__file__)"` 找出绝对路径。

Enter these debugger commands one at a time. Use `n` for next, `s` to step in, `w` for the stack, `p` to inspect and `q` to quit. The first breakpoint stops after the sequence has been built.

```text
b langchain_core/runnables/base.py:3458
c
p [type(step).__name__ for step in self.steps]
p repr(input)
w
```

然后用 `list 3468,3486` 找到 `for i, step` 行，给循环体下断点，每次继续后打印 `i, input_`。最后一次命中后仍可能再次进入同名函数，因为实验为了输出又调用了一次链。调试 LangGraph 并发节点时，优先用支持多线程的 IDE，关闭「仅调试我的代码」，或在主线程的 `after_tick` 观察所有任务的写入。

Find the loop with `list 3468,3486`, break inside it and watch `i, input_` on each pass. The lab invokes the chain again for printing. For worker threads use a thread-aware debugger with library stepping enabled, or inspect pending writes on the main thread in `after_tick`.

## 如何读追踪结果 · Reading a trace

`scripts/points.json` 和 `scripts/stages.json` 保存每章选择的函数、永久链接和本地语句位置。`trace_lab.py` 用 Python profile 回调记录函数进入事件，包括新线程。编号是首次进入的顺序，行末的 `xN` 是调用次数。次数不是调用深度或耗时。生成器可能被多次恢复。标为 Extra 的位置是延伸阅读。完整调用栈以调试器为准。请只对实验使用该追踪脚本。

The trace records selected functions, including new Python threads. The number is first-entry order, and `xN` is the call count. The count is not nesting depth or latency. Generators may resume many times. Extra rows cover alternative paths. Inspect a debugger stack to establish caller relationships.

## 固定源码 · Source snapshots

| PyPI package | Version | GitHub |
| --- | --- | --- |
| langchain | 1.7.0 | [10e4924](https://github.com/langchain-ai/langchain/tree/10e49245bf80fac129416d3857e21cc03abd7db8/libs/langchain_v1) |
| langchain-core | 1.9.5 | [7f78534](https://github.com/langchain-ai/langchain/tree/7f785342578c8a3b0353fdf2fa25438c57c8f84c/libs/core) |
| langgraph | 1.3.5 | [452cf7c](https://github.com/langchain-ai/langgraph/tree/452cf7cd7941c826eac700af27374650198dca13/libs/langgraph) |
| langgraph-prebuilt | 1.2.0 | [452cf7c](https://github.com/langchain-ai/langgraph/tree/452cf7cd7941c826eac700af27374650198dca13/libs/prebuilt) |
| langgraph-checkpoint | 4.4.1 | [af4c305](https://github.com/langchain-ai/langgraph/tree/af4c30515ad5aca88394c1845cf81a5245355b84/libs/checkpoint) |

上游 monorepo 里的包可以独立发布。点击源码链接时先检查路径，再看提交。文中的下划线方法用于阅读实现，业务代码优先使用公开接口。版本升级后先对照测试和类型，再更新断点。

Packages in one monorepo can ship independently. Match the package and commit before comparing implementation details. Private methods are reading aids. Use public APIs in application code, and recheck the tests and types before moving breakpoints to another release.

## 官方资料 · Official references

- [Models](https://docs.langchain.com/oss/python/langchain/models) · [Agents](https://docs.langchain.com/oss/python/langchain/agents) · [Structured output](https://docs.langchain.com/oss/python/langchain/structured-output)
- [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api) · [Pregel](https://docs.langchain.com/oss/python/langgraph/pregel) · [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) · [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [Python API reference](https://reference.langchain.com/python/) · [GitBook Git Sync](https://gitbook.com/docs/getting-started/git-sync)

官方文档会持续更新。若和本书实验有差异，请优先对照表格里的版本。Official guides evolve. Reproduce this edition against the versions above.
