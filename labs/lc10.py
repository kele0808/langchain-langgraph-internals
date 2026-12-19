from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableLambda

class Catalog(BaseRetriever):
    docs: list[Document]

    def _get_relevant_documents(self, query, *, run_manager):
        return [d for d in self.docs if d.metadata["sku"] == query]

catalog = Catalog(docs=[
    Document(page_content="8 units", metadata={"sku": "A7", "source": "p2"}),
    Document(page_content="0 units", metadata={"sku": "B2", "source": "p9"}),
])
def cite(docs):
    return " ".join(f"[{d.metadata['source']}] {d.page_content}" for d in docs)

prompt = ChatPromptTemplate.from_template("{question} -> {context}")
pack = {"docs": catalog, "question": RunnablePassthrough()} | RunnablePassthrough.assign(
    context=lambda row: cite(row["docs"])
)
def render(row):
    return prompt.invoke(row).to_string() if row["docs"] else "unknown"

pipeline = pack | RunnableLambda(render)
assert pipeline.invoke("A7") == "Human: A7 -> [p2] 8 units"
assert pipeline.invoke("Z0") == "unknown"
print(pipeline.invoke("A7"), pipeline.invoke("Z0"))
