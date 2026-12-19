from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import AIMessage
from langchain_core.output_parsers import StrOutputParser

model = FakeListChatModel(responses=["first", "second"], cache=False)
message = model.invoke("A7")
bundle = model.generate([[message], [message]])
texts = [[g.message.content for g in row] for row in bundle.generations]
assert isinstance(message, AIMessage)
assert texts == [["second"], ["first"]]
assert StrOutputParser().invoke(message) == "first"
print(type(message).__name__, message.content, texts)
