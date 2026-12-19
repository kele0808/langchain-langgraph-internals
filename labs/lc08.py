from pydantic import BaseModel, Field
from langchain_core.exceptions import OutputParserException
from langchain_core.output_parsers import JsonOutputParser, PydanticOutputParser

class Stock(BaseModel):
    count: int = Field(ge=0, strict=True)

raw = '{"count": "7"}'
assert JsonOutputParser().invoke(raw) == {"count": "7"}
parser = PydanticOutputParser(pydantic_object=Stock)
try:
    parser.invoke(raw)
except OutputParserException as exc:
    print(type(exc).__name__, type(exc.__cause__).__name__)
else:
    raise AssertionError("strict schema accepted a string")
stock = parser.invoke('{"count": 7}')
assert stock.count == 7
print(stock)
