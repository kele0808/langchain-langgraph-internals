import asyncio
from langchain_core.runnables import RunnableLambda

async def main():
    gate = asyncio.Event()
    async def work(i):
        if i == 0:
            await gate.wait()
        if i == 1:
            raise ValueError("bad item")
        return i * 10

    task = RunnableLambda(work)
    order = []
    async for index, value in task.abatch_as_completed(
        [0, 1, 2], config={"max_concurrency": 3}, return_exceptions=True
    ):
        order.append(index)
        if index == 1:
            assert isinstance(value, ValueError)
        if len(order) == 2:
            gate.set()
    assert order[-1] == 0
    rows = await task.abatch([0, 1, 2], return_exceptions=True)
    assert rows[0] == 0 and isinstance(rows[1], ValueError) and rows[2] == 20
    print(sorted(order[:2]), order[-1], [type(x).__name__ for x in rows])

asyncio.run(main())
