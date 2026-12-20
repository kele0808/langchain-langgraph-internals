# 目录

* [阅读指南](README.md)
* [架构总览与源码地图](architecture.md)
* [智能体学习时间线](timeline.md)

## Part I · LangChain

* [LC01 · 一行管道背后的三次调用](langchain/lc01.md)
* [LC02 · 并行分支与字典合并](langchain/lc02.md)
* [LC03 · 模板何时变成消息](langchain/lc03.md)
* [LC04 · 聊天模型的两层结果](langchain/lc04.md)
* [LC05 · 流式输出在哪一步被攒齐](langchain/lc05.md)
* [LC06 · 异步批处理与结果顺序](langchain/lc06.md)
* [LC07 · 重试边界决定写几次](langchain/lc07.md)
* [LC08 · 能解析 JSON 就够了吗](langchain/lc08.md)
* [LC09 · 工具函数与调用信封](langchain/lc09.md)
* [LC10 · 从检索结果走到可核对的提示词](langchain/lc10.md)
* [LC11 · 拆开 create_agent 的工具循环](langchain/lc11.md)
* [LC12 · 中间件的洋葱顺序](langchain/lc12.md)
* [LC13 · 结构化响应如何自我修正](langchain/lc13.md)
* [LC14 · Runnable 协议全景与配置传递](langchain/lc14.md)
* [LC15 · 绑定、分支、回退与事件流](langchain/lc15.md)
* [LC16 · create_agent 如何建图](langchain/lc16.md)
* [LC17 · Callback、Tracer 与 contextvars](langchain/lc17.md)

## Part II · LangGraph

* [LG01 · 从类型声明到可执行图](langgraph/lg01.md)
* [LG02 · 同一轮的两个写入](langgraph/lg02.md)
* [LG03 · 消息的身份、替换与删除](langgraph/lg03.md)
* [LG04 · 静态边、条件边与 Command](langgraph/lg04.md)
* [LG05 · 深入 Pregel 的一轮调度](langgraph/lg05.md)
* [LG06 · 动态分发与归并](langgraph/lg06.md)
* [LG07 · 从事件还原图状态](langgraph/lg07.md)
* [LG08 · 检查点里有什么](langgraph/lg08.md)
* [LG09 · 中断后从哪里继续](langgraph/lg09.md)
* [LG10 · 失败重试与待提交写入](langgraph/lg10.md)
* [LG11 · 父图、子图与运行上下文](langgraph/lg11.md)
* [LG12 · 从历史检查点分叉](langgraph/lg12.md)
* [LG13 · 结课实战 · 库存查询与订单审批](langgraph/lg13.md)
* [LG14 · Channel 接口与各实现](langgraph/lg14.md)
* [LG15 · Pregel 主循环与任务准备](langgraph/lg15.md)
* [LG16 · Checkpoint 结构与 saver 接口](langgraph/lg16.md)
* [LG17 · interrupt/resume 的内部写入](langgraph/lg17.md)
* [LG18 · ReAct 与 create_react_agent / ToolNode](langgraph/lg18.md)
* [LG19 · BaseStore 长期记忆与 Checkpointer 分工](langgraph/lg19.md)
* [LG20 · 多 Agent Handoff 与控制权交接](langgraph/lg20.md)
* [LG21 · Functional API 与 CachePolicy](langgraph/lg21.md)
* [LG22 · 多路 stream_mode 与 get_stream_writer](langgraph/lg22.md)

## Agent · 应用与调试线

* [S01 · 从空回复写出工具循环](agent/s01.md)
* [S02 · 让工具声明参数并返回回执](agent/s02.md)
* [S03 · 在历史中更正一张回执](agent/s03.md)
* [S04 · 用两条边接回模型](agent/s04.md)
* [S05 · 把手写图换成 create_agent](agent/s05.md)
* [S06 · 在两张回执中找对库存](agent/s06.md)
* [S07 · 把工具失败分成三条路径](agent/s07.md)
* [S08 · 在工具入口拦下一次读取](agent/s08.md)
* [S09 · 让人决定是否执行工具](agent/s09.md)
* [S10 · 审批时看见的库存还能用吗](agent/s10.md)

## 附录

* [调试与版本](debugging.md)
