"""Live demo 1: chat models on gemma4:e2b. Plain-Python copy of demo1_chat_models.ipynb: run with  python demo1_chat_models.py"""

# ---- Cell 1: Message: a dataclass with a Literal role  (Slide 12 · CLICK 1)
import json
from dataclasses import asdict, dataclass, field
from typing import Literal, Protocol

import ollama

Role = Literal["system", "user", "assistant"]


@dataclass
class Message:
    role: Role
    content: str


print(Message("user", "hi"))

# ---- Cell 2: ChatModel: the protocol  (Slide 12 · CLICK 2)
class ChatModel(Protocol):
    name: str

    def reply(self, messages: list[Message]) -> str: ...

# ---- Cell 3: BaseModel: shared plumbing  (Slide 12 · CLICK 3)
class BaseModel:
    """Shared plumbing: a model name and a call counter. Children write _answer()."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.calls = 0

    def reply(self, messages: list[Message]) -> str:
        self.calls += 1
        return self._answer(messages)

    def _answer(self, messages: list[Message]) -> str:
        raise NotImplementedError

# ---- Cell 4: Two children: OllamaModel and JSONModel  (Slide 12 · CLICK 3)
class OllamaModel(BaseModel):
    def __init__(self, name: str = "gemma4:e2b", temperature: float = 0.2) -> None:
        super().__init__(name)
        self.temperature = temperature

    def _answer(self, messages: list[Message]) -> str:
        response = ollama.chat(model=self.name,
                               messages=[asdict(m) for m in messages],
                               options={"temperature": self.temperature})
        return response.message.content


class JSONModel(OllamaModel):
    """Same model, but Ollama is told to answer with valid JSON only."""

    def _answer(self, messages: list[Message]) -> str:
        response = ollama.chat(model=self.name,
                               messages=[asdict(m) for m in messages],
                               format="json",
                               options={"temperature": self.temperature})
        return response.message.content

# ---- Cell 5: Conversation: a dataclass that talks to any ChatModel  (Slide 12 · CLICK 4)
@dataclass
class Conversation:
    system_prompt: str
    messages: list[Message] = field(default_factory=list)

    def __post_init__(self) -> None:          # runs right after the generated __init__
        self.messages.append(Message("system", self.system_prompt))

    def ask(self, model: ChatModel, question: str) -> str:
        self.messages.append(Message("user", question))
        answer = model.reply(self.messages)
        self.messages.append(Message("assistant", answer))
        return answer

# ---- Cell 6: Run it with both models  (Slide 12 · CLICK 5)
models: list[ChatModel] = [OllamaModel(), JSONModel()]

for model in models:
    chat = Conversation("You are a Python tutor. Keep answers under 40 words.")
    print(f"--- {type(model).__name__} ({model.name})")
    for q in ["Name three built-in Python types.", "Which of them is mutable?"]:
        print(f"user: {q}")
        print(f"bot:  {chat.ask(model, q)}")
    print(f"({len(chat.messages)} messages in history, {model.calls} calls)")

# ---- Cell 7: The JSON answer is data we can use  (Slide 12 · CLICK 5)
chat = Conversation('Reply only with JSON like {"types": ["..."]}')
raw = chat.ask(JSONModel(), "List three built-in Python types.")
data = json.loads(raw)           # a real dict now, not just text
print(type(data).__name__, data)

# ---- Cell 8: Live: add a third model in a few lines  (Slide 12 · CLICK 6)
class LoggingModel(OllamaModel):
    def _answer(self, messages: list[Message]) -> str:
        print(f"[log] sending {len(messages)} messages to {self.name}")
        return super()._answer(messages)


chat = Conversation("You are a Python tutor. One sentence only.")
print(chat.ask(LoggingModel(), "What is inheritance?"))

# ---- Cell 9: Planned mistake: a model with the wrong method name  (Slide 12 · CLICK 7)
try:
    class WrongModel:
        name = "wrong"

        def respond(self, messages):
            return "hi"


    Conversation("test").ask(WrongModel(), "hello?")
except Exception as err:
    print('planned mistake ->', type(err).__name__, err)
