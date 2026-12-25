from langgraph.channels.ephemeral_value import EphemeralValue
from langgraph.channels.last_value import LastValue
from langgraph.channels.topic import Topic
from langgraph.errors import EmptyChannelError, InvalidUpdateError

last = LastValue(int)
assert last.update([1]) is True
assert last.get() == 1
try:
    last.update([2, 3])
    raise AssertionError("expected InvalidUpdateError")
except InvalidUpdateError:
    pass

# accumulate=False clears previous values at the start of each update call.
topic = Topic(str, accumulate=False)
assert topic.update(["a", "b"]) is True
assert topic.get() == ["a", "b"]
assert topic.update(["c"]) is True
assert topic.get() == ["c"]

# EphemeralValue clears when update receives an empty sequence (end of step).
ephemeral = EphemeralValue(str)
assert ephemeral.update(["go"]) is True
assert ephemeral.get() == "go"
assert ephemeral.update([]) is True
try:
    ephemeral.get()
    raise AssertionError("expected EmptyChannelError")
except EmptyChannelError:
    pass
print(last.get(), topic.get(), "empty-after-clear")
