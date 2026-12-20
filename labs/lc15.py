from langchain_core.runnables import RunnableBranch, RunnableLambda

primary = RunnableLambda(lambda n: n / 0)
backup = RunnableLambda(lambda n: {"fallback": n})
safe = primary.with_fallbacks([backup])
assert safe.invoke(3) == {"fallback": 3}

branch = RunnableBranch(
    (lambda x: x.get("kind") == "sku", RunnableLambda(lambda x: x["sku"].upper())),
    RunnableLambda(lambda x: "OTHER"),
)
assert branch.invoke({"kind": "sku", "sku": "a7"}) == "A7"
assert branch.invoke({"kind": "misc"}) == "OTHER"

bound = RunnableLambda(lambda x, prefix="": f"{prefix}{x}").bind(prefix="SKU:")
assert bound.invoke("A7") == "SKU:A7"
print(safe.invoke(3), branch.invoke({"kind": "sku", "sku": "a7"}), bound.invoke("A7"))
