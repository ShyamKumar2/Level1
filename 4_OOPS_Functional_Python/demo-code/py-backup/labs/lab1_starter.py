"""Lab 1: classes, dataclasses, inheritance, protocols. Plain-Python copy of lab1_starter.ipynb: run with  python lab1_starter.py"""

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

# TODO 1: make Message a dataclass with two fields, role (str) and content (str),
#         and a property called tokens that returns the number of words in content.
class Message:
    pass

# ---- Cell 3: Check TODO 1  (Slide 13 · CLICK 1)
def t1():
    m = need("Message")("user", "three small words")
    assert m == need("Message")("user", "three small words"), "a dataclass should give you =="
    assert m.tokens == 3, f"tokens should be 3, got {m.tokens}"

check("TODO 1 Message", t1)

# ---- Cell 4: TODO 2 · methods  (Slide 13 · CLICK 2)
# TODO 2: finish Conversation. Write these four methods:
#   add(self, role, content)   append a Message to self.messages
#   __len__(self)              the number of messages
#   total_tokens(self)         add up m.tokens for every message
#   trim(self, keep_last)      keep the FIRST message (the system prompt) plus the last keep_last messages
@dataclass
class Conversation:
    messages: list = field(default_factory=list)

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
# TODO 3: write OllamaModel, a child of BaseModel.
#         Its _answer(self, prompt) sends the prompt to the model named self.name and returns the text:
#             response = ollama.chat(model=..., messages=[{"role": "user", "content": ...}])
#             return response.message.content
#         Do not write reply(): BaseModel already has it.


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
# TODO 4: write OllamaHTTPModel. Do NOT inherit from BaseModel.
#         Give it a reply(self, prompt) method that POSTs to http://localhost:11434/api/chat with httpx:
#             body = {"model": MODEL, "stream": False, "messages": [{"role": "user", "content": prompt}]}
#             r = httpx.post(url, json=body, timeout=120)
#         and returns r.json()["message"]["content"].
#         It still counts as a ChatModel. Why?


# ---- Cell 9: Check TODO 4  (Slide 13 · CLICK 4)
def t4():
    http_model = need("OllamaHTTPModel")()
    assert not isinstance(http_model, BaseModel), "OllamaHTTPModel should NOT inherit from BaseModel"
    got = ask_all([http_model, need("OllamaModel")(MODEL)], "Reply with one word: hi")
    print("  answers:", got)
    assert len(got) == 2 and all(isinstance(a, str) and a.strip() for a in got), f"got {got}"

check("TODO 4 OllamaHTTPModel", t4)
