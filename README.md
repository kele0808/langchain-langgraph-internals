# LangChain × LangGraph 源码精读

**From a single `invoke` to the Pregel scheduler** · Python 3.12 · 中文 / English

[阅读路线 · Roadmap](docs/README.md) · [双语目录 · Contents](docs/SUMMARY.md) · [调试指南 · Debugging](docs/debugging.md) · [第一章 · Start reading](docs/langchain/lc01.md)

从一条库存查询出发，读懂模型调用、工具分派和状态提交，最后亲手恢复一个等待人工审批的订单。所有实验都使用真实框架，模型回复由本地脚本给出。安装后无需 API Key。

Trace an inventory query from its first model call to a resumable approval workflow. The labs run the actual libraries with deterministic local responses. No provider account is required.

## 运行实验 · Run the labs

```bash
git clone https://github.com/kele0808/langchain-langgraph-internals.git
cd langchain-langgraph-internals
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python labs/lc01.py
python labs/lg05.py
```

Windows PowerShell 用户用 `py -3.12 -m venv .venv` 和 `.\.venv\Scripts\Activate.ps1` 创建并激活环境。

The examples target LangChain 1.7.0, langchain-core 1.9.5, LangGraph 1.3.5, langgraph-prebuilt 1.2.0 and langgraph-checkpoint 4.4.1.

- [LangChain 实验 · LC01–LC13](labs/lc01.py) · Runnable → LCEL → models → tools → agents
- [LangGraph 实验 · LG01–LG13](labs/lg01.py) · StateGraph → Pregel → persistence → approval
- [全部脚本 · All labs](labs/)

## 追踪和验证 · Trace and verify

```bash
python scripts/trace_lab.py lc11
python scripts/trace_lab.py lg05
python scripts/check.py
```

每章包含完整实验、实测顺序、固定提交的源码链接、断点变量和带解答的练习。检查脚本核对本地链接、代码块、安装包函数行号和全部实验输出。

Each chapter includes a lab, an observed trace, pinned source links, watch expressions and a worked exercise. The check script tests local links, embedded code, installed function ranges and the output of every lab.

## GitBook 和离线阅读 · GitBook and offline reading

GitBook 的 Git Sync 选择本仓库的 `main` 分支和仓库根目录，根配置 `.gitbook.yaml` 指向 `docs/`。直接在 GitHub 阅读可从[目录](docs/SUMMARY.md)开始。

For GitBook Git Sync, select this repository, branch `main`, and the repository root. The configuration points to `docs/`. The [contents](docs/SUMMARY.md) also work directly on GitHub.

安装 [Pandoc](https://pandoc.org/installing.html) 3 后运行 `python scripts/build_reader.py`，用浏览器直接打开生成的 `book.html`。离线版包含全文、章节搜索和折叠答案。上游源码链接需要联网。

With Pandoc 3 installed, run `python scripts/build_reader.py` and open `book.html` in a browser. The reader includes the text, search and collapsible answers. Upstream source links require a connection.
