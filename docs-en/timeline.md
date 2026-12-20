# Agent learning timeline

<a href="https://kele-1.gitbook.io/kele-docs/timeline" class="button secondary">简体中文</a>

Start with a customer asking how many A7 units are left. The first five labs follow one receipt from a Python list into a compiled graph—you will meet message/tool protocols (LC03/LC09), Runnable pipes and parallel assign (LC01/LC02), and graph edges with superstep writes (LG04/LG05). The next five add multiple requests, access rules and approval, focusing on PUSH tasks (LG06), tool-boundary middleware (LC12/LG11), and interrupt/resume (LG08–LG09/LG13). Each experiment runs standalone without an API key; the prediction column lines up with each chapter’s breakpoint table. Read source chapters in LC01/LC02 → LG01/LG02 → LG05/LG06 order before jumping ahead.

[Setup and debugging](debugging.md) · [Start with S01](agent/s01.md) · [Reading guide](README.md)

## Choose a question

| Experiment | Predict before running | Read alongside |
| --- | --- | --- |
| [S01 · Build a tool loop from an empty reply](agent/s01.md) | Why does inventory lookup continue after an empty reply? | [LC04](langchain/lc04.md) · [LC09](langchain/lc09.md) |
| [S02 · Give a tool a schema and a receipt](agent/s02.md) | How can one stock function return either a string or a ToolMessage? | [LC09](langchain/lc09.md) · [LC03](langchain/lc03.md) |
| [S03 · Correct one receipt in message history](agent/s03.md) | A receipt says 7 instead of 8. How can we correct it and keep the question and request? | [LG01](langgraph/lg01.md) · [LG03](langgraph/lg03.md) |
| [S04 · Route a tool result back to the model](agent/s04.md) | After removing the Python loop, who checks requests and who runs the model again? | [LG04](langgraph/lg04.md) · [LG05](langgraph/lg05.md) |
| [S05 · Replace the hand-built graph with create_agent](agent/s05.md) | The four messages are identical. What work did the factory take over? | [LC11](langchain/lc11.md) · [LC16](langchain/lc16.md) · [LG06](langgraph/lg06.md) |
| [S06 · Match two receipts to the right products](agent/s06.md) | A7 has 8 units and B2 has 3. What if the receipt for B2 arrives first? | [LG06](langgraph/lg06.md) · [LC11](langchain/lc11.md) |
| [S07 · Trace three kinds of tool failure](agent/s07.md) | Which errors return to the model when a name is misspelled, an argument is missing or an SKU is absent? | [LC09](langchain/lc09.md) · [LG10](langgraph/lg10.md) |
| [S08 · Block a lookup at the tool boundary](agent/s08.md) | Both requests have receipts. How can we prove the restricted B2 was never read? | [LC12](langchain/lc12.md) · [LG11](langgraph/lg11.md) |
| [S09 · Pause for a human decision before execution](agent/s09.md) | Why does a rejected lookup produce a receipt? How does approval continue the original task? | [LG08](langgraph/lg08.md) · [LG09](langgraph/lg09.md) |
| [S10 · Can approvals rely on an old stock quote?](agent/s10.md) | Three orders see 8 units. If approvals for 2 and then 7 arrive, what should happen to the second order? | [LG09](langgraph/lg09.md) · [LG13](langgraph/lg13.md) |

## Compare experiments

```bash
python labs/s01.py
python scripts/compare_stages.py s04 s05
python scripts/trace_lab.py s05
python scripts/trace_lab.py s10
```

1. S01, S04 and S05 should yield the same four messages. Cover the last line and identify the message proving that the inventory tool produced 8.
2. Diff S04 and S05. Mark where the conditional edge, tool node and compilation statement disappear. Locate their equivalents inside the factory linked from S05.
3. Draw three rows for S10. Record stock at the pause, the balance on resumption and the outcome. Explain the difference between the query count and review entries.

## Default and alternate routes

- **Default**: [S01](agent/s01.md)→[S05](agent/s05.md) for intuition, then [LC01](langchain/lc01.md)→[LC16](langchain/lc16.md) and [LG01](langgraph/lg01.md)→[LG17](langgraph/lg17.md), finishing with [S06](agent/s06.md)→[S10](agent/s10.md) and [LG13](langgraph/lg13.md). See the [architecture map](architecture.md).
- For models and tools: read [LC01](langchain/lc01.md) through [LC16](langchain/lc16.md).
- For scheduling and recovery: read [LG01](langgraph/lg01.md) through [LG17](langgraph/lg17.md).
- For a working project first: run [S01](agent/s01.md) through [S10](agent/s10.md) and jump to source chapters from the table when a breakpoint is unclear.
