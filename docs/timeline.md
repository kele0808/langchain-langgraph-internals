# 智能体学习时间线

<a href="https://kele-1.gitbook.io/kele-docs/en/timeline" class="button secondary">English</a>

从顾客的一句「A7 还有几件？」开始。前五站追踪同一张回执怎样从 Python 列表走进编译图——你会反复看到三类源码机制：**消息列表与工具协议**（LC03/LC09）、**Runnable 管道与并行 assign**（LC01/LC02）、**图上的边与超步写入**（LG04/LG05）。后五站把查询放到有多个请求、访问限制和人工审批的订单里，重点换成 **PUSH 任务**（LG06）、**工具边界中间件**（LC12/LG11）与 **interrupt/resume**（LG08–LG09/LG13）。每站都能单独运行，不需要 API 密钥；预测列里的问题刻意对准对应章节的断点表。

[安装与调试](debugging.md) · [从第一站开始](agent/s01.md) · [回到阅读指南](README.md)

## 先选一个问题

| 实验 | 运行前先预测 | 对照阅读 |
| --- | --- | --- |
| [S01 · 从空回复写出工具循环](agent/s01.md) | 模型返回空字符串，库存查询为什么还能继续？ | [LC04](langchain/lc04.md) · [LC09](langchain/lc09.md) |
| [S02 · 让工具声明参数并返回回执](agent/s02.md) | 同一个库存函数为何有时返回字符串，有时返回 ToolMessage？ | [LC09](langchain/lc09.md) · [LC03](langchain/lc03.md) |
| [S03 · 在历史中更正一张回执](agent/s03.md) | 工具把 8 写成了 7。怎样更正这条记录，同时保留原来的提问和请求？ | [LG01](langgraph/lg01.md) · [LG03](langgraph/lg03.md) |
| [S04 · 用两条边接回模型](agent/s04.md) | 移除 Python 循环以后，谁检查请求，谁让模型再运行一次？ | [LG04](langgraph/lg04.md) · [LG05](langgraph/lg05.md) |
| [S05 · 把手写图换成 create_agent](agent/s05.md) | 四条消息完全相同，工厂替你做了哪些工作？ | [LC11](langchain/lc11.md) · [LC16](langchain/lc16.md) · [LG06](langgraph/lg06.md) |
| [S06 · 在两张回执中找对库存](agent/s06.md) | A7 还有 8 件，B2 还有 3 件。先拿到 B2 的回执会把数量填反吗？ | [LG06](langgraph/lg06.md) · [LC11](langchain/lc11.md) |
| [S07 · 把工具失败分成三条路径](agent/s07.md) | 工具名拼错、漏传参数、库存表缺货号，哪些错误能回到模型？ | [LC09](langchain/lc09.md) · [LG10](langgraph/lg10.md) |
| [S08 · 在工具入口拦下一次读取](agent/s08.md) | 两个请求都有回执，如何证明受限的 B2 从未被读取？ | [LC12](langchain/lc12.md) · [LG11](langgraph/lg11.md) |
| [S09 · 让人决定是否执行工具](agent/s09.md) | 用户拒绝查询后为什么还有工具回执？批准时又怎样接回原任务？ | [LG08](langgraph/lg08.md) · [LG09](langgraph/lg09.md) |
| [S10 · 审批时看见的库存还能用吗](agent/s10.md) | 三张订单都看到 8 件。先批准 2 件，再批准 7 件，第二张订单该怎么处理？ | [LG09](langgraph/lg09.md) · [LG13](langgraph/lg13.md) |

## 对照实验

```bash
python labs/s01.py
python scripts/compare_stages.py s04 s05
python scripts/trace_lab.py s05
python scripts/trace_lab.py s10
```

1. S01、S04 和 S05 应得到相同的四条消息。遮住最后一句，找出哪条消息可以证明库存工具真的给出了 8。
2. 比较 S04 与 S05 的差异，圈出消失的条件边、工具节点和编译语句。到 S05 的工厂源码中逐一找回它们。
3. 在 S10 画三行订单。第一列填暂停时的库存，第二列填恢复时的余额，最后一列记录扣减结果。检查查询次数和审批节点进入次数为何不同。

## 默认与备选路线

- **默认**： [S01](agent/s01.md)→[S05](agent/s05.md) 建立直觉，再读 [LC01](langchain/lc01.md)→[LC16](langchain/lc16.md) 与 [LG01](langgraph/lg01.md)→[LG17](langgraph/lg17.md)，最后用 [S06](agent/s06.md)→[S10](agent/s10.md) 与 [LG13](langgraph/lg13.md) 综合。见[架构总览](architecture.md)。
- 先学模型与工具：从 [LC01](langchain/lc01.md) 读到 [LC16](langchain/lc16.md)。
- 先学调度和恢复：从 [LG01](langgraph/lg01.md) 读到 [LG17](langgraph/lg17.md)。
- 先做完整项目：连续跑完 [S01](agent/s01.md) 到 [S10](agent/s10.md)，遇到不理解的断点再按表回查源码章。
