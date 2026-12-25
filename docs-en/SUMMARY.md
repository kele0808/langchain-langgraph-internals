# Table of contents

* [Start here](README.md)
* [Architecture map](architecture.md)
* [Agent learning timeline](timeline.md)

## Part I · LangChain

* [LC01 · Inside a three-step pipeline](langchain/lc01.md)
* [LC02 · Parallel branches and assignment](langchain/lc02.md)
* [LC03 · From templates to messages](langchain/lc03.md)
* [LC04 · The two axes of generation](langchain/lc04.md)
* [LC05 · Finding a streaming barrier](langchain/lc05.md)
* [LC06 · Async batches and result order](langchain/lc06.md)
* [LC07 · Where retries duplicate writes](langchain/lc07.md)
* [LC08 · Syntax and schema validation](langchain/lc08.md)
* [LC09 · Tool schemas and call envelopes](langchain/lc09.md)
* [LC10 · Retrieval with evidence](langchain/lc10.md)
* [LC11 · Opening the agent loop](langchain/lc11.md)
* [LC12 · Middleware nesting and graph hooks](langchain/lc12.md)
* [LC13 · Retrying structured responses](langchain/lc13.md)
* [LC14 · Runnable protocol and config plumbing](langchain/lc14.md)
* [LC15 · Bindings, branches, fallbacks and event streams](langchain/lc15.md)
* [LC16 · How create_agent builds the graph](langchain/lc16.md)
* [LC17 · Callbacks, tracers, and contextvars](langchain/lc17.md)

## Part II · LangGraph

* [LG01 · Compiling a graph](langgraph/lg01.md)
* [LG02 · Concurrent writes and reducers](langgraph/lg02.md)
* [LG03 · Message identity and deletion](langgraph/lg03.md)
* [LG04 · Static edges, branches and commands](langgraph/lg04.md)
* [LG05 · A superstep inside Pregel](langgraph/lg05.md)
* [LG06 · Dynamic fan-out with Send](langgraph/lg06.md)
* [LG07 · Reading a graph event stream](langgraph/lg07.md)
* [LG08 · Anatomy of a checkpoint](langgraph/lg08.md)
* [LG09 · Resuming an interrupt](langgraph/lg09.md)
* [LG10 · Retries and pending writes](langgraph/lg10.md)
* [LG11 · Subgraphs and runtime context](langgraph/lg11.md)
* [LG12 · Forking a saved execution](langgraph/lg12.md)
* [LG13 · Capstone · Inventory and approval](langgraph/lg13.md)
* [LG14 · Channel interfaces and implementations](langgraph/lg14.md)
* [LG15 · Pregel main loop and task preparation](langgraph/lg15.md)
* [LG16 · Checkpoint shape and saver APIs](langgraph/lg16.md)
* [LG17 · Internals of interrupt and resume writes](langgraph/lg17.md)
* [LG18 · ReAct with create_react_agent and ToolNode](langgraph/lg18.md)
* [LG19 · BaseStore long-term memory vs checkpointer](langgraph/lg19.md)
* [LG20 · Multi-agent handoff and control transfer](langgraph/lg20.md)
* [LG21 · Functional API and CachePolicy](langgraph/lg21.md)
* [LG22 · Multi-mode streaming and get_stream_writer](langgraph/lg22.md)

## Agent · Application track

* [S01 · Build a tool loop from an empty reply](agent/s01.md)
* [S02 · Give a tool a schema and a receipt](agent/s02.md)
* [S03 · Correct one receipt in message history](agent/s03.md)
* [S04 · Route a tool result back to the model](agent/s04.md)
* [S05 · Replace the hand-built graph with create_agent](agent/s05.md)
* [S06 · Match two receipts to the right products](agent/s06.md)
* [S07 · Trace three kinds of tool failure](agent/s07.md)
* [S08 · Block a lookup at the tool boundary](agent/s08.md)
* [S09 · Pause for a human decision before execution](agent/s09.md)
* [S10 · Can approvals rely on an old stock quote?](agent/s10.md)

## Appendix

* [Debugging and versions](debugging.md)
