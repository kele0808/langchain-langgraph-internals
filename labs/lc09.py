from langchain_core.tools import tool
from langchain_core.messages import ToolMessage

@tool
def lookup(sku: str, units: int = 1) -> str:
    """Look up available stock for a product."""
    return f"{sku}:{8 - units}"

args = {"sku": "A7", "units": "2"}
raw = lookup.invoke(args)
msg = lookup.invoke({"type": "tool_call", "id": "c1", "name": "lookup", "args": args})
assert raw == "A7:6"
assert isinstance(msg, ToolMessage) and msg.tool_call_id == "c1"
assert msg.content == raw
print(lookup.args_schema.model_json_schema()["required"], raw, msg.tool_call_id)
