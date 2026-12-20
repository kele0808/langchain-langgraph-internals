# LangChain × LangGraph 源码精读

[**English**](README.en.md) · [在线阅读](https://kele-1.gitbook.io/kele-docs) · [时间线](docs/timeline.md) · [中文目录](docs/SUMMARY.md) · [调试指南](docs/debugging.md)

从一条库存查询出发，按十站时间线读懂模型循环、工具绑定、消息合并和图调度，最后恢复一个等待人工审批的订单。每一章都有独立的中英文页面。点击标题下方的 **English** 即可阅读对应的英文版。

## 运行实验

使用 Python 3.12。实验在真实框架中运行，本地脚本提供模型回复。安装后无需 API Key。

```bash
git clone https://github.com/kele0808/langchain-langgraph-internals.git
cd langchain-langgraph-internals
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python agent/s01.py
python agent/s05.py
python labs/lg05.py
```

Windows PowerShell 用户用 `py -3.12 -m venv .venv` 和 `.\.venv\Scripts\Activate.ps1` 创建并激活环境。

- [时间线第一站](docs/agent/s01.md) · 从手写循环到订单审批
- [LangChain 深读](docs/langchain/lc01.md) · 从 Runnable 到智能体
- [LangGraph 深读](docs/langgraph/lg01.md) · 从 StateGraph 到审批恢复
- [全部实验脚本](labs/)

## 追踪和验证

```bash
python scripts/trace_lab.py s05
python scripts/compare_stages.py s04 s05
python scripts/check.py
```

检查脚本核对每个语言按钮的目标、两版代码块、源码摘录和源码链接，再运行 26 个实验、10 个阶段程序，并核对追踪行。

## 发布和离线阅读

GitBook 通过 `gitbook-docs.yaml` 同步 `main` 分支。默认中文内容在 `docs/`，英文内容在 `docs-en/`。新增章节时，请保持两版文件路径和章节编号一致。

安装 [Pandoc 3](https://pandoc.org/installing.html) 后运行 `python scripts/build_reader.py`，用浏览器打开 `book.html`。点击右上角语言按钮可切换同一章的语言。全文搜索仅匹配当前语言，访问上游源码需要联网。
