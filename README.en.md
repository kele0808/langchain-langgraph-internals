# LangChain × LangGraph Internals

[**简体中文**](README.md) · [Read online](https://kele-1.gitbook.io/kele-docs/en/) · [Timeline](docs-en/timeline.md) · [Contents](docs-en/SUMMARY.md) · [Debugging](docs-en/debugging.md)

Follow one inventory lookup through a ten-stage timeline: the model loop, tool binding, message merging and graph scheduling, then a resumable approval. Each chapter has separate Chinese and English pages. Select **简体中文** below the heading to open the same chapter in Chinese.

## Run the labs

Use Python 3.12. The labs run the actual libraries with scripted local responses. No provider account is required.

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

For Windows PowerShell use `py -3.12 -m venv .venv` and `.\.venv\Scripts\Activate.ps1`.

- [Timeline, first stage](docs-en/agent/s01.md) · From a hand-written loop to order approval
- [LangChain deep dives](docs-en/langchain/lc01.md) · From runnables to agents
- [LangGraph deep dives](docs-en/langgraph/lg01.md) · From StateGraph to resumable approvals
- [All scripts](labs/)

## Trace and verify

```bash
python scripts/trace_lab.py s05
python scripts/compare_stages.py s04 s05
python scripts/check.py
```

The checker verifies language button destinations, code blocks, quoted source and source links in both editions. It runs all 26 labs and 10 stage programs, and checks the trace lines.

## Publishing and offline reading

GitBook syncs `main` through `gitbook-docs.yaml`. The default Chinese edition lives in `docs/` and English in `docs-en/`. Keep chapter IDs and relative paths aligned when adding pages.

Install [Pandoc 3](https://pandoc.org/installing.html), run `python scripts/build_reader.py` and open `book.html`. The language button at the top right switches the current chapter. Full-text search covers the active language. Source links require an internet connection.
