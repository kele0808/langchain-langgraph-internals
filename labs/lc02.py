from langchain_core.runnables import RunnableLambda, RunnablePassthrough

split = RunnableLambda(str.strip) | {
    "key": str.upper,
    "size": len,
}
label = RunnablePassthrough.assign(
    tag=lambda row: f"{row['key']}/{row['size']}",
    keys=lambda row: sorted(row),
)
result = (split | label).invoke("  sku  ")
assert result["keys"] == ["key", "size"]
assert result["tag"] == "SKU/3"
print(result["tag"], result["keys"])
