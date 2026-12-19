from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

prompt = ChatPromptTemplate.from_messages([
    ("system", "Answer in {lang}"),
    MessagesPlaceholder("history", optional=True, n_messages=1),
    ("human", "{question}"),
]).partial(lang="zh")
assert prompt.input_variables == ["question"]
assert len(prompt.invoke("stock?").to_messages()) == 2
value = prompt.invoke({
    "question": "stock?",
    "history": [("human", "item?"), ("ai", "A7")],
})
rows = [(m.type, m.content) for m in value.to_messages()]
assert rows == [("system", "Answer in zh"), ("ai", "A7"), ("human", "stock?")]
print(type(value).__name__, rows)
