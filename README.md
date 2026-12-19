# LangChain × LangGraph 源码精读

**From a single `invoke` to the Pregel scheduler** · Python 3.12 · 中文 / English

[双语目录 · Contents](docs/SUMMARY.md) · [调试指南 · Debugging](docs/debugging.md) · [第一章 · Start reading](docs/langchain/lc01.md)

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
