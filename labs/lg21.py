from langgraph.cache.memory import InMemoryCache
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.func import entrypoint, task
from langgraph.types import CachePolicy, Command, interrupt

side_effects = {"calls": 0}
cache_hits = {"calls": 0}


@task
def bump(n: int) -> int:
    side_effects["calls"] += 1
    return n + 1


@entrypoint(checkpointer=InMemorySaver())
def durable_flow(n: int) -> int:
    value = bump(n).result()
    decision = interrupt({"need": "ack", "value": value})
    return value if decision == "ok" else value - 1


cfg = {"configurable": {"thread_id": "durable"}}
paused = durable_flow.invoke(10, cfg)
assert "__interrupt__" in paused
assert side_effects["calls"] == 1
resumed = durable_flow.invoke(Command(resume="ok"), cfg)
assert resumed == 11
assert side_effects["calls"] == 1  # task not re-executed on resume


@task(cache_policy=CachePolicy(ttl=60))
def double(n: int) -> int:
    cache_hits["calls"] += 1
    return n * 2


@entrypoint(checkpointer=InMemorySaver(), cache=InMemoryCache())
def cached_flow(n: int) -> int:
    return double(n).result()


first = cached_flow.invoke(3, {"configurable": {"thread_id": "c1"}})
second = cached_flow.invoke(3, {"configurable": {"thread_id": "c2"}})
assert first == second == 6
assert cache_hits["calls"] == 1  # second thread reuses cached task result

print(resumed, side_effects["calls"], first, cache_hits["calls"])
