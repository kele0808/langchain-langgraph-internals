# Timeline

<a href="https://kele-1.gitbook.io/kele-docs/timeline" class="button secondary">简体中文</a>

The main path has ten stages. Each stage adds one mechanism to the same inventory lookup. Run the program, then read the pinned source. The LC and LG chapters are deep dives beside this path.

[Start at S01](agent/s01.md) · [Guide](README.md)

## How to read

1. Cover the observed output and write down the message types and whether the tool runs.
2. Run `python agent/sNN.py`, then `python scripts/trace_lab.py sNN`. Read `xN`. A second entry matters as much as the first.
3. Read the quoted source lines, then set a breakpoint.
4. Run `python scripts/compare_stages.py s04 s05` to see which lines changed between neighboring stages.

## Layers

| Layer | Stages | Question |
| --- | --- | --- |
| Loop and tools | [S01](agent/s01.md) → [S02](agent/s02.md) → [S06](agent/s06.md) → [S07](agent/s07.md) | Who calls the tool, and where a failure returns. |
| State and graph | [S03](agent/s03.md) → [S04](agent/s04.md) → [S05](agent/s05.md) | How messages merge and the loop becomes edges. |
| Control | [S08](agent/s08.md) → [S09](agent/s09.md) | Where hooks and approval sit. |
| Integration | [S10](agent/s10.md) | Which step resume does not repeat. |

## Stages

| Stage | Mechanism | Motto | Lines |
| --- | --- | --- | --- |
| [S01](agent/s01.md) | Hand-written loop | One loop is enough | 31 |
| [S02](agent/s02.md) | Bind tool schemas | The model sees the tool first | 53 |
| [S03](agent/s03.md) | MessagesState merge | The channel merges history | 32 |
| [S04](agent/s04.md) | Hand-built graph | The loop becomes two edges | 46 |
| [S05](agent/s05.md) | create_agent assembly | The factory assembles the graph | 36 |
| [S06](agent/s06.md) | Several calls | Each call runs once | 30 |
| [S07](agent/s07.md) | Failure boundary | Validation failures return to the model | 38 |
| [S08](agent/s08.md) | Middleware | Cross-cutting logic stays outside | 45 |
| [S09](agent/s09.md) | Approval interrupt | The tool has not run at the pause | 43 |
| [S10](agent/s10.md) | Order approval | Resume does not repeat the lookup | 83 |

The line counts are the stage program lengths.

## Where the deep dives sit

| After | Then read |
| --- | --- |
| S02 | [LC09](langchain/lc09.md) |
| S03 | [LG03](langgraph/lg03.md) |
| S04 | [LG01](langgraph/lg01.md) · [LG04](langgraph/lg04.md) · [LG05](langgraph/lg05.md) · [LG06](langgraph/lg06.md) |
| S05 | [LC11](langchain/lc11.md) · [LC12](langchain/lc12.md) · [LC13](langchain/lc13.md) |
| S08 | [LC12](langchain/lc12.md) |
| S09 | [LG08](langgraph/lg08.md) · [LG09](langgraph/lg09.md) |
| S10 | [LG13](langgraph/lg13.md) |

LC01 through LC08, LC10, LG02, LG07 and LG10 through LG12 stay in the contents. They explain composition, invocation, conflicting writes and recovery.

## Compare two stages

```bash
python scripts/compare_stages.py s01 s02
python scripts/compare_stages.py s04 s05
python scripts/compare_stages.py s09 s10
```

S04 and S05 compare the hand-built graph with the factory graph. The loop shape matches. Binding, the state schema and the router come from different places.
