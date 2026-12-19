from collections.abc import Iterator
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableGenerator, RunnableLambda

def upper(parts: Iterator[str]) -> Iterator[str]:
    for part in parts:
        if part:
            yield part.upper()

base = FakeListChatModel(responses=["abc"]) | StrOutputParser()
buffered = list((base | RunnableLambda(str.upper)).stream("go"))
live = list((base | RunnableGenerator(upper)).stream("go"))
assert buffered == ["ABC"] and live == ["A", "B", "C"]
print(buffered, live)
