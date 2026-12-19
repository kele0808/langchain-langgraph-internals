from langchain_core.runnables import RunnableLambda, RunnableSequence

clean = RunnableLambda(lambda s: s.strip())
length = clean | len
chain = length | (lambda n: {"size": n})

assert isinstance(chain, RunnableSequence)
assert len(chain.steps) == 3
assert chain.invoke("  LC  ") == {"size": 2}
print([type(s).__name__ for s in chain.steps], chain.invoke("  LC  "))
