# 时间线

<a href="https://kele-1.gitbook.io/kele-docs/en/timeline" class="button secondary">English</a>

主线只有十站。每一站在同一条库存查询上增加一个机制。先跑程序，再对照固定版本的源码。LC 和 LG 各章是这条主线旁边的深读。

[从 S01 开始](agent/s01.md) · [阅读指南](README.md)

## 怎么读

1. 先遮住实测输出，写下消息类型和工具会不会运行。
2. 运行 `python agent/sNN.py`，再运行 `python scripts/trace_lab.py sNN`。看 `xN`，第二次进入和第一次同样重要。
3. 打开本章「先看源码」里的行，再下断点。
4. 用 `python scripts/compare_stages.py s04 s05` 看相邻两站改了哪些行。

## 四层

| 层 | 站点 | 这一层回答什么 |
| --- | --- | --- |
| 循环与工具 | [S01](agent/s01.md) → [S02](agent/s02.md) → [S06](agent/s06.md) → [S07](agent/s07.md) | 谁调用工具，失败回到哪里。 |
| 状态与图 | [S03](agent/s03.md) → [S04](agent/s04.md) → [S05](agent/s05.md) | 消息怎样合并，循环怎样变成边。 |
| 控制 | [S08](agent/s08.md) → [S09](agent/s09.md) | 钩子和审批挂在哪里。 |
| 组合 | [S10](agent/s10.md) | 恢复之后，哪一步不用重做。 |

## 站点

| 站 | 机制 | 格言 | 行数 |
| --- | --- | --- | --- |
| [S01](agent/s01.md) | 手写循环 | 一个循环就够了 | 31 |
| [S02](agent/s02.md) | 绑定工具 schema | 模型先看见工具 | 53 |
| [S03](agent/s03.md) | MessagesState 合并 | 历史由通道合并 | 32 |
| [S04](agent/s04.md) | 手写模型工具图 | 循环变成两条边 | 46 |
| [S05](agent/s05.md) | create_agent 组装 | 工厂负责组装 | 36 |
| [S06](agent/s06.md) | 多个工具调用 | 每个调用各执行一次 | 30 |
| [S07](agent/s07.md) | 失败边界 | 校验失败回到模型 | 38 |
| [S08](agent/s08.md) | 中间件 | 横切逻辑挂在外面 | 45 |
| [S09](agent/s09.md) | 审批中断 | 暂停时工具还没跑 | 43 |
| [S10](agent/s10.md) | 订单审批 | 恢复时查询不再重做 | 83 |

行数是各站程序的文件行数。

## 深读放在哪一站之后

| 读完 | 再读 |
| --- | --- |
| S02 | [LC09](langchain/lc09.md) |
| S03 | [LG03](langgraph/lg03.md) |
| S04 | [LG01](langgraph/lg01.md) · [LG04](langgraph/lg04.md) · [LG05](langgraph/lg05.md) · [LG06](langgraph/lg06.md) |
| S05 | [LC11](langchain/lc11.md) · [LC12](langchain/lc12.md) · [LC13](langchain/lc13.md) |
| S08 | [LC12](langchain/lc12.md) |
| S09 | [LG08](langgraph/lg08.md) · [LG09](langgraph/lg09.md) |
| S10 | [LG13](langgraph/lg13.md) |

LC01 到 LC08、LC10，以及 LG02、LG07、LG10 到 LG12，仍然按目录阅读。它们解释组合、调用、状态冲突和恢复。

## 对照两站

```bash
python scripts/compare_stages.py s01 s02
python scripts/compare_stages.py s04 s05
python scripts/compare_stages.py s09 s10
```

S04 和 S05 对照的是手写图和工厂图。循环形状相同，绑定、状态 schema 和路由函数的来源不同。
