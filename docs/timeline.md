# 时间线 · Agent timeline

**One mechanism per stage** · Python 3.12 · 中文 / English

主线只有十站。每一站在同一条库存查询上增加一个机制。先跑程序，再对照固定版本的源码。LC 和 LG 各章是这条主线旁边的深读，不必挡在 `create_agent` 前面。

The main path has ten stages. Each stage adds one mechanism to the same inventory lookup. Run the program, then read the pinned source. The LC and LG chapters are deep dives beside this path.

[从 S01 开始 · Start](agent/s01.md) · [对照两站 · Compare](#对照两站--compare-two-stages) · [阅读指南 · Guide](README.md)

## 怎么读 · How to read

1. 先遮住实测输出，写下消息类型和工具会不会运行。Predict the message types and whether the tool runs.
2. 运行 `python agent/sNN.py`，再运行 `python scripts/trace_lab.py sNN`。看 `xN`，第二次进入和第一次同样重要。Run the stage and the trace. A second entry matters as much as the first.
3. 打开本章「先看源码」里的行，再下断点。Read the quoted lines before setting a breakpoint.
4. 用 `python scripts/compare_stages.py s04 s05` 看相邻两站改了哪些行。Diff two neighboring stages.

## 四层 · Layers

| 层 / Layer | 站点 / Stages | 这一层回答什么 / Question |
| --- | --- | --- |
| 循环与工具 / Loop and tools | [S01](agent/s01.md) → [S02](agent/s02.md) → [S06](agent/s06.md) → [S07](agent/s07.md) | 谁调用工具，失败回到哪里。Who calls the tool, and where a failure returns. |
| 状态与图 / State and graph | [S03](agent/s03.md) → [S04](agent/s04.md) → [S05](agent/s05.md) | 消息怎样合并，循环怎样变成边。How messages merge and the loop becomes edges. |
| 控制 / Control | [S08](agent/s08.md) → [S09](agent/s09.md) | 钩子和审批挂在哪里。Where hooks and approval sit. |
| 组合 / Integration | [S10](agent/s10.md) | 恢复之后，哪一步不用重做。Which step resume does not repeat. |

## 站点 · Stages

| 站 / Stage | 机制 / Mechanism | 格言 / Motto | 行数 / Lines |
| --- | --- | --- | --- |
| [S01](agent/s01.md) | 手写循环 / Hand-written loop | 一个循环就够了 | 31 |
| [S02](agent/s02.md) | 绑定工具 schema / Bind tool schemas | 模型先看见工具 | 53 |
| [S03](agent/s03.md) | MessagesState 合并 / Channel merge | 历史由通道合并 | 32 |
| [S04](agent/s04.md) | 手写模型工具图 / Hand-built graph | 循环变成两条边 | 46 |
| [S05](agent/s05.md) | create_agent 组装 / Factory assembly | 工厂负责组装 | 36 |
| [S06](agent/s06.md) | 多个工具调用 / Several calls | 每个调用各执行一次 | 30 |
| [S07](agent/s07.md) | 失败边界 / Failure boundary | 校验失败回到模型 | 38 |
| [S08](agent/s08.md) | 中间件 / Middleware | 横切逻辑挂在外面 | 45 |
| [S09](agent/s09.md) | 审批中断 / Approval interrupt | 暂停时工具还没跑 | 43 |
| [S10](agent/s10.md) | 订单审批 / Order approval | 恢复时查询不再重做 | 83 |

行数是各站程序的文件行数。The line counts are the stage program lengths.

## 深读放在哪一站之后 · Where the deep dives sit

| 读完 / After | 再读 / Then read |
| --- | --- |
| S02 | [LC09 工具信封](langchain/lc09.md) |
| S03 | [LG03 消息身份](langgraph/lg03.md) |
| S04 | [LG01 编译](langgraph/lg01.md) · [LG04 边](langgraph/lg04.md) · [LG05 Pregel](langgraph/lg05.md) · [LG06 Send](langgraph/lg06.md) |
| S05 | [LC11 工具循环](langchain/lc11.md) · [LC12 中间件](langchain/lc12.md) · [LC13 结构化输出](langchain/lc13.md) |
| S08 | [LC12 洋葱顺序](langchain/lc12.md) |
| S09 | [LG08 检查点](langgraph/lg08.md) · [LG09 中断](langgraph/lg09.md) |
| S10 | [LG13 结课](langgraph/lg13.md) |

LC01 到 LC08、LC10，以及 LG02、LG07、LG10 到 LG12，仍然按原目录阅读。它们解释组合、调用、状态冲突和恢复，不需要先成为主线的前置章节。

LC01–LC08, LC10, LG02, LG07 and LG10–LG12 stay in the contents. They explain composition, invocation, conflicting writes and recovery.

## 对照两站 · Compare two stages

```bash
python scripts/compare_stages.py s01 s02
python scripts/compare_stages.py s04 s05
python scripts/compare_stages.py s09 s10
```

S04 和 S05 对照的是手写图和工厂图。循环形状相同，绑定、状态 schema 和路由函数的来源不同。

S04 and S05 compare the hand-built graph with the factory graph. The loop shape matches. Binding, the state schema and the router come from different places.
