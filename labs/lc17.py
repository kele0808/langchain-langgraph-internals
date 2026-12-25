from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.runnables import RunnableLambda, RunnableParallel


class RunTree(BaseCallbackHandler):
    """Record parent→child run_id edges from on_chain_start."""

    def __init__(self) -> None:
        self.edges: list[tuple[str | None, str]] = []

    def on_chain_start(self, serialized, inputs, *, run_id, parent_run_id=None, **kwargs):
        self.edges.append(
            (None if parent_run_id is None else str(parent_run_id), str(run_id))
        )


def unique_children(edges):
    kids = [child for parent, child in edges if parent is not None]
    return kids, {parent for parent, child in edges if parent is not None}


# Parallel branches share one parent run_id; children stay distinct.
tree = RunTree()
parallel = RunnableParallel(
    left=RunnableLambda(lambda n: n + 1),
    right=RunnableLambda(lambda n: n * 2),
)
assert parallel.invoke(3, config={"callbacks": [tree]}) == {"left": 4, "right": 6}
kids, parents = unique_children(tree.edges)
assert len(kids) == 2 and len(set(kids)) == 2
assert len(parents) == 1

# Async sequence still builds a parent/child tree via the same callback manager API.
async_tree = RunTree()


async def _ainvoke():
    chain = RunnableLambda(lambda n: n) | RunnableLambda(lambda n: n + 1)
    return await chain.ainvoke(10, config={"callbacks": [async_tree]})


import asyncio

assert asyncio.run(_ainvoke()) == 11
async_kids, async_parents = unique_children(async_tree.edges)
assert async_kids and len(async_parents) == 1

# batch() fans work across contexts; each root run stays isolated (no shared parent).
batch_tree = RunTree()
assert RunnableLambda(lambda n: n * n).batch(
    [2, 3, 4], config={"callbacks": [batch_tree]}
) == [4, 9, 16]
batch_roots = [child for parent, child in batch_tree.edges if parent is None]
assert len(batch_roots) == 3 and len(set(batch_roots)) == 3

print(
    "parallel-parent",
    len(parents),
    "async-children",
    len(async_kids),
    "batch-roots",
    len(batch_roots),
)
