# LangChain × LangGraph Internals

[**简体中文**](README.md) · [Read online](https://kele-1.gitbook.io/kele-docs/en/) · [Contents](docs-en/SUMMARY.md) · [Architecture map](docs-en/architecture.md) · [Debugging](docs-en/debugging.md)

Trace an inventory query from its first model call to a resumable approval workflow. Each chapter has separate Chinese and English pages. Select **简体中文** below the heading to open the same chapter in Chinese.

## Run the labs

Use Python 3.12. The labs run the actual libraries with scripted local responses. No provider account is required.

```bash
git clone https://github.com/kele0808/langchain-langgraph-internals.git
cd langchain-langgraph-internals
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python labs/s01.py
python labs/lc01.py
python labs/lg05.py
```

For Windows PowerShell use `py -3.12 -m venv .venv` and `.\.venv\Scripts\Activate.ps1`.

- [Architecture map](docs-en/architecture.md) · Default route and one-invoke call chain
- [Agent learning timeline](docs-en/timeline.md) · From a manual tool loop to resuming three orders
- [LangChain, chapter one](docs-en/langchain/lc01.md) · From runnables to agents
- [LangGraph, chapter one](docs-en/langgraph/lg01.md) · From StateGraph to resumable approvals
- [Lab scripts](labs/lc01.py)

## Trace and verify

```bash
python scripts/compare_stages.py s04 s05
python scripts/trace_lab.py s09
python scripts/trace_lab.py lc11
python scripts/trace_lab.py lg05
python scripts/check.py
```

The checker verifies language button destinations, code blocks, source excerpts and source links in both editions. It runs every lab, checks output and start/resume counts, and validates breakpoint tables against the recorded first entries.

## Publishing and offline reading

GitBook syncs `main` through `gitbook-docs.yaml`. The default Chinese edition lives in `docs/` and English in `docs-en/`. Keep chapter IDs and relative paths aligned when adding pages.

Install [Pandoc 3](https://pandoc.org/installing.html), run `python scripts/build_reader.py` and open `book.html`. The language button at the top right switches the current chapter. Full-text search covers the active language. Lab links download embedded scripts. Upstream source links require an internet connection.
