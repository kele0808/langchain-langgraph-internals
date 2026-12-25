from langchain_core.runnables import RunnableLambda
from langchain_core.runnables.config import ensure_config, merge_configs, patch_config

step = RunnableLambda(
    lambda x, config: {
        "value": x,
        "tags": sorted(config.get("tags") or []),
        "sku": (config.get("metadata") or {}).get("sku"),
    }
)
cfg = ensure_config({"run_name": "outer", "tags": ["a"]})
merged = merge_configs(cfg, {"tags": ["b"], "metadata": {"sku": "A7"}})
child = merge_configs(patch_config(merged, run_name="inner"), {"tags": ["c"]})
result = step.invoke("ok", child)
assert result == {"value": "ok", "tags": ["a", "b", "c"], "sku": "A7"}
assert child.get("run_name") == "inner"
print(result["sku"], result["tags"], child["run_name"])
