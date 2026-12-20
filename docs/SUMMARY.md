# Table of contents

* [阅读指南 · Start here](README.md)
* [时间线 · Agent timeline](timeline.md)
* [调试与版本 · Debugging and versions](debugging.md)

## Agent timeline

* [S01 · 手写模型与工具循环 / The loop you write yourself](agent/s01.md)
* [S02 · 把工具 schema 绑到模型上 / Bind the tool schema](agent/s02.md)
* [S03 · 消息历史由图通道合并 / Channel merge](agent/s03.md)
* [S04 · 自己编译模型与工具图 / Hand-built graph](agent/s04.md)
* [S05 · create_agent 编译出同一条循环 / Factory assembly](agent/s05.md)
* [S06 · 每个未回答的调用各执行一次 / Several calls](agent/s06.md)
* [S07 · 分清能回到模型的失败 / Failure boundary](agent/s07.md)
* [S08 · 把横切逻辑挂在循环外面 / Middleware](agent/s08.md)
* [S09 · 工具运行前先等人批准 / Approval interrupt](agent/s09.md)
* [S10 · 订单审批里复用这条循环 / Order approval](agent/s10.md)

## Part I · LangChain

* [LC01 · 一行管道背后的三次调用 / Inside a three-step pipeline](langchain/lc01.md)
* [LC02 · 并行分支与字典合并 / Parallel branches and assignment](langchain/lc02.md)
* [LC03 · 模板何时变成消息 / From templates to messages](langchain/lc03.md)
* [LC04 · 聊天模型的两层结果 / The two axes of generation](langchain/lc04.md)
* [LC05 · 流式输出在哪一步被攒齐 / Finding a streaming barrier](langchain/lc05.md)
* [LC06 · 异步批处理与结果顺序 / Async batches and result order](langchain/lc06.md)
* [LC07 · 重试边界决定写几次 / Where retries duplicate writes](langchain/lc07.md)
* [LC08 · 能解析 JSON 就够了吗 / Syntax and schema validation](langchain/lc08.md)
* [LC09 · 工具函数与调用信封 / Tool schemas and call envelopes](langchain/lc09.md)
* [LC10 · 从检索结果走到可核对的提示词 / Retrieval with evidence](langchain/lc10.md)
* [LC11 · 拆开 create_agent 的工具循环 / Opening the agent loop](langchain/lc11.md)
* [LC12 · 中间件的洋葱顺序 / Middleware nesting and graph hooks](langchain/lc12.md)
* [LC13 · 结构化响应如何自我修正 / Retrying structured responses](langchain/lc13.md)

## Part II · LangGraph

* [LG01 · 从类型声明到可执行图 / Compiling a graph](langgraph/lg01.md)
* [LG02 · 同一轮的两个写入 / Concurrent writes and reducers](langgraph/lg02.md)
* [LG03 · 消息的身份、替换与删除 / Message identity and deletion](langgraph/lg03.md)
* [LG04 · 静态边、条件边与 Command / Static edges, branches and commands](langgraph/lg04.md)
* [LG05 · 深入 Pregel 的一轮调度 / A superstep inside Pregel](langgraph/lg05.md)
* [LG06 · 动态分发与归并 / Dynamic fan-out with Send](langgraph/lg06.md)
* [LG07 · 从事件还原图状态 / Reading a graph event stream](langgraph/lg07.md)
* [LG08 · 检查点里有什么 / Anatomy of a checkpoint](langgraph/lg08.md)
* [LG09 · 中断后从哪里继续 / Resuming an interrupt](langgraph/lg09.md)
* [LG10 · 失败重试与待提交写入 / Retries and pending writes](langgraph/lg10.md)
* [LG11 · 父图、子图与运行上下文 / Subgraphs and runtime context](langgraph/lg11.md)
* [LG12 · 从历史检查点分叉 / Forking a saved execution](langgraph/lg12.md)
* [LG13 · 结课实战 · 库存查询与订单审批 / Capstone · Inventory and approval](langgraph/lg13.md)
