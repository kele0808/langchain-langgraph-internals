# 目录

* [阅读指南](README.md)
* [时间线](timeline.md)
* [调试与版本](debugging.md)

## 时间线

* [S01 · 手写模型与工具循环](agent/s01.md)
* [S02 · 把工具 schema 绑到模型上](agent/s02.md)
* [S03 · 消息历史由图通道合并](agent/s03.md)
* [S04 · 自己编译模型与工具图](agent/s04.md)
* [S05 · create_agent 编译出同一条循环](agent/s05.md)
* [S06 · 每个未回答的调用各执行一次](agent/s06.md)
* [S07 · 分清能回到模型的失败](agent/s07.md)
* [S08 · 把横切逻辑挂在循环外面](agent/s08.md)
* [S09 · 工具运行前先等人批准](agent/s09.md)
* [S10 · 订单审批里复用这条循环](agent/s10.md)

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
