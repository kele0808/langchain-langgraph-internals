from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.runnables import RunnableLambda

class Trace(BaseCallbackHandler):
    def on_chain_start(self, serialized, inputs, *, run_id, parent_run_id=None,
                       tags=None, **kwargs):
        runs[run_id] = (parent_run_id, tags)

def flaky(x):
    calls.append("read")
    if calls.count("read") == 1:
        raise TimeoutError
    return x

for wide in (False, True):
    runs, calls = {}, []
    write = RunnableLambda(lambda x: calls.append("write") or x)
    read = RunnableLambda(flaky)
    opts = dict(retry_if_exception_type=(TimeoutError,),
                stop_after_attempt=2, wait_exponential_jitter=False)
    flow = (write | read).with_retry(**opts) if wide else write | read.with_retry(**opts)
    assert flow.invoke(7, {"callbacks": [Trace()], "tags": ["lab"]}) == 7
    assert sum(parent is None for parent, _ in runs.values()) == 1
    assert all("lab" in tags for _, tags in runs.values())
    assert calls.count("write") == 1 + int(wide)
    print(calls)
