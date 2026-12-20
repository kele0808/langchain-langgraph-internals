# 调试与版本

<a href="https://kele-1.gitbook.io/kele-docs/en/debugging" class="button secondary">English</a>

## 把实验跑起来

在项目根目录使用 Python 3.12。脚本需要启用 assert，请勿使用 `-O`。安装依赖需要联网，之后的实验使用本地数据。若你有全局 LangSmith 跟踪设置，请先关闭，以便离线调试。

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

Windows PowerShell 下可以替换环境创建和激活命令。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:LANGSMITH_TRACING = "false"
$env:LANGCHAIN_TRACING_V2 = "false"
python scripts/trace_lab.py lc01
```

## 第一次下断点

```bash
python -m pdb labs/lc01.py
```

复制下面的命令，逐行输入。断点路径相对 Python 导入目录。`c` 继续运行，`n` 走一行，`s` 进入调用，`w` 查看栈，`p` 求值，`q` 退出。Windows 可用 `python -c "import langchain_core.runnables.base as b; print(b.__file__)"` 找出绝对路径。

```text
b langchain_core/runnables/base.py:3458
c
p [type(step).__name__ for step in self.steps]
p repr(input)
w
```

然后用 `list 3468,3486` 找到 `for i, step` 行，给循环体下断点，每次继续后打印 `i, input_`。最后一次命中后仍可能再次进入同名函数，因为实验为了输出又调用了一次链。

LangGraph 上请把断点放在**超步边界**而不是节点函数的第一行：`PregelLoop.after_tick` 里能看到本轮所有 `task.writes` 尚未合并进通道；单步进去某个 worker 线程只看见该任务的局部入参（LG06 的 `read` 只收到 `{i, sku}`）。并发度调高只会改变线程调度顺序，不会改变 LG05 的通道隔离结论——若你看到「同一步两个节点读到不同 x」，先确认自己是在 after_tick 之前观察的。

`scripts/trace_lab.py` 的编号是「函数首次启动」次序，不是调用栈深度。长文的「源码推演」可以慢慢读，但 `~~~src` 块不要手改——`python scripts/check.py` 会与 site-packages 逐字比对。恢复中断后节点会**重入**（LG09），`starts` 可能大于 1 而 `resumes` 仍为 0。关闭生成器迭代（LG12 的 history）不会多算一次启动，这和「没跑到 yield 的协程」是同一套监测语义。

## 如何读追踪结果

`scripts/points.json` 记录每章选择的函数、源码永久链接和本地断点位置。使用 Python 3.12 的 `sys.monitoring` 在同一个解释器内观察主线程和工作线程。脚本先打印实验输出，结束后再按每个函数第一次执行的顺序列出汇总。编号不代表调用深度。标为「延伸」的函数在本次运行中没有命中。

| 列 | 观察事件 | 怎样理解 |
| --- | --- | --- |
| `starts` | `PY_START` | 函数体开始执行。只创建生成器而不迭代时不会增加。 |
| `resumes` | `PY_RESUME` | 从暂停处正常恢复。通过异常进入的 `PY_THROW` 单独处理，不计在内。 |

用 [LC05](langchain/lc05.md) 验证。两条管道各消费一次 abc，`_stream` 启动两次，每次从三个 yield 各恢复一次，共六次恢复。再看 [LG12](langgraph/lg12.md)，找到目标后就停止遍历，关闭生成器不会多算一次启动。在 [S09](agent/s09.md) 中恢复工作流时，节点可以从头执行，应观察启动列。

```bash
python scripts/compare_stages.py s04 s05
python scripts/trace_lab.py s09
python scripts/check.py
```

全量检查逐项核对实验输出和计数。跨线程的首次进入次序可能不同，因此实际运行按函数名比较。需要判断谁调用了谁时，请在断点查看完整调用栈。

## 固定源码

| PyPI 包 | 版本 | GitHub |
| --- | --- | --- |
| langchain | 1.7.0 | [10e4924](https://github.com/langchain-ai/langchain/tree/10e49245bf80fac129416d3857e21cc03abd7db8/libs/langchain_v1) |
| langchain-core | 1.9.5 | [7f78534](https://github.com/langchain-ai/langchain/tree/7f785342578c8a3b0353fdf2fa25438c57c8f84c/libs/core) |
| langgraph | 1.3.5 | [452cf7c](https://github.com/langchain-ai/langgraph/tree/452cf7cd7941c826eac700af27374650198dca13/libs/langgraph) |
| langgraph-prebuilt | 1.2.0 | [452cf7c](https://github.com/langchain-ai/langgraph/tree/452cf7cd7941c826eac700af27374650198dca13/libs/prebuilt) |
| langgraph-checkpoint | 4.4.1 | [af4c305](https://github.com/langchain-ai/langgraph/tree/af4c30515ad5aca88394c1845cf81a5245355b84/libs/checkpoint) |

上游 monorepo 里的包可以独立发布。点击源码链接时先检查路径，再看提交。文中的下划线方法用于阅读实现，业务代码优先使用公开接口。版本升级后先对照测试和类型，再更新断点。

## 官方资料

- [模型](https://docs.langchain.com/oss/python/langchain/models) · [智能体](https://docs.langchain.com/oss/python/langchain/agents) · [结构化输出](https://docs.langchain.com/oss/python/langchain/structured-output)
- [图接口](https://docs.langchain.com/oss/python/langgraph/graph-api) · [Pregel](https://docs.langchain.com/oss/python/langgraph/pregel) · [持久化](https://docs.langchain.com/oss/python/langgraph/persistence) · [中断](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [Python 接口参考](https://reference.langchain.com/python/) · [GitBook 仓库同步](https://gitbook.com/docs/getting-started/git-sync)

官方文档会持续更新。若和本书实验有差异，请优先对照表格里的版本。
