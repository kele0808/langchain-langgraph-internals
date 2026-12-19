from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware
from langchain_core.language_models.fake_chat_models import FakeListChatModel

events = []
class Observe(AgentMiddleware):
    def before_model(self, state, runtime):
        events.append(self.name + ":before")
    def wrap_model_call(self, request, handler):
        events.append(self.name + ":enter")
        result = handler(request)
        events.append(self.name + ":exit")
        return result
    def after_model(self, state, runtime):
        events.append(self.name + ":after")

class A(Observe): pass
class B(Observe): pass

agent = create_agent(FakeListChatModel(responses=["ok"]), middleware=[A(), B()])
agent.invoke({"messages": [("human", "hi")]})
assert events == ["A:before", "B:before", "A:enter", "B:enter",
                  "B:exit", "A:exit", "B:after", "A:after"]
print(" ".join(events))
