"""Lab 1 model answer. Plain-Python copy of lab1_solution.ipynb: run with  python lab1_solution.py"""

# ---- Cell 1: Setup: run this first  (Slide 13 · CLICK 5)
def check(label, test):
    """Run one test function and print PASS or FAIL (it never stops the notebook)."""
    try:
        test()
        print(f"PASS  {label}")
    except Exception as err:
        print(f"FAIL  {label}: {type(err).__name__}: {err}")


def need(name):
    if name not in globals():
        raise NameError(f"{name} is not written yet")
    return globals()[name]


from typing import Protocol

import httpx
import ollama

MODEL = "gemma4:e2b"


class ChatModel(Protocol):
    def reply(self, prompt: str) -> str: ...


class BaseModel:
    def __init__(self, name: str) -> None:
        self.name = name

    def reply(self, prompt: str) -> str:
        return f"[{self.name}] {self._answer(prompt)}"

    def _answer(self, prompt: str) -> str:
        raise NotImplementedError


def ask_all(models: list[ChatModel], prompt: str) -> list[str]:
    return [m.reply(prompt) for m in models]

# ---- Cell 2: TODO 1 · dataclass  (Slide 13 · CLICK 1)
from dataclasses import dataclass, field


@dataclass
class Message:
    role: str
    content: str

    @property
    def tokens(self) -> int:
        return len(self.content.split())

# ---- Cell 3: Check TODO 1  (Slide 13 · CLICK 1)
def t1():
    m = need("Message")("user", "three small words")
    assert m == need("Message")("user", "three small words"), "a dataclass should give you =="
    assert m.tokens == 3, f"tokens should be 3, got {m.tokens}"

check("TODO 1 Message", t1)

# ---- Cell 4: TODO 2 · methods  (Slide 13 · CLICK 2)
@dataclass
class Conversation:
    messages: list[Message] = field(default_factory=list)

    def add(self, role: str, content: str) -> None:
        self.messages.append(Message(role, content))

    def __len__(self) -> int:
        return len(self.messages)

    def total_tokens(self) -> int:
        return sum(m.tokens for m in self.messages)

    def trim(self, keep_last: int) -> None:
        if len(self.messages) > keep_last + 1:
            self.messages = [self.messages[0]] + self.messages[-keep_last:]

# ---- Cell 5: Check TODO 2  (Slide 13 · CLICK 2)
def t2():
    c = need("Conversation")()
    c.add("system", "be brief")
    for i in range(6):
        c.add("user", f"question number {i}")
    assert len(c) == 7, f"len should be 7, got {len(c)}"
    assert c.total_tokens() == 20, f"total_tokens should be 20, got {c.total_tokens()}"
    c.trim(keep_last=2)
    got = [m.content for m in c.messages]
    assert got == ["be brief", "question number 4", "question number 5"], f"after trim: {got}"

check("TODO 2 Conversation", t2)

# ---- Cell 6: TODO 3 · inheritance  (Slide 13 · CLICK 3)
class OllamaModel(BaseModel):
    def _answer(self, prompt: str) -> str:
        response = ollama.chat(model=self.name, messages=[{"role": "user", "content": prompt}])
        return response.message.content

# ---- Cell 7: Check TODO 3  (Slide 13 · CLICK 3)
def t3():
    model = need("OllamaModel")(MODEL)
    answer = model.reply("Reply with one word: hello")
    print("  gemma said:", answer)
    assert isinstance(answer, str), "reply should return a string"
    assert answer.startswith(f"[{MODEL}] "), "BaseModel.reply adds the [name] label for you: do not override reply"
    assert len(answer) > len(MODEL) + 3, "the model's answer is empty"

check("TODO 3 OllamaModel", t3)

# ---- Cell 8: TODO 4 · protocol  (Slide 13 · CLICK 4)
class OllamaHTTPModel:
    """No parent class, but it has reply(), so it matches the ChatModel protocol."""

    def __init__(self, url: str = "http://localhost:11434/api/chat") -> None:
        self.url = url

    def reply(self, prompt: str) -> str:
        body = {"model": MODEL, "stream": False, "messages": [{"role": "user", "content": prompt}]}
        r = httpx.post(self.url, json=body, timeout=120)
        r.raise_for_status()
        return r.json()["message"]["content"]

# ---- Cell 9: Check TODO 4  (Slide 13 · CLICK 4)
def t4():
    http_model = need("OllamaHTTPModel")()
    assert not isinstance(http_model, BaseModel), "OllamaHTTPModel should NOT inherit from BaseModel"
    got = ask_all([http_model, need("OllamaModel")(MODEL)], "Reply with one word: hi")
    print("  answers:", got)
    assert len(got) == 2 and all(isinstance(a, str) and a.strip() for a in got), f"got {got}"

check("TODO 4 OllamaHTTPModel", t4)
