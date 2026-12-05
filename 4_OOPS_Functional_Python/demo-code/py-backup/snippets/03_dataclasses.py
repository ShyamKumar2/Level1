"""Snippet 3: dataclasses. Plain-Python copy of 03_dataclasses.ipynb: run with  python 03_dataclasses.py"""

# ---- Cell 1: A dataclass writes __init__, __repr__ and __eq__  (Slide 8 · CLICK 1)
from dataclasses import dataclass, field, asdict


@dataclass
class Message:
    role: str
    content: str


m = Message("user", "hi")
print(m)                                   # free __repr__
print(m == Message("user", "hi"))          # free __eq__: True this time
print(m.role, m.content)

# ---- Cell 2: Defaults and frozen=True  (Slide 8 · CLICK 2)
@dataclass(frozen=True)
class ModelConfig:
    model: str = "gemma4:e2b"
    temperature: float = 0.2


default = ModelConfig()
careful = ModelConfig(temperature=0.0)
print(default)
print(careful)

# ---- Cell 3: Planned mistake: changing a frozen config  (Slide 8 · CLICK 2)
try:
    careful.temperature = 1.5
except Exception as err:
    print('planned mistake ->', type(err).__name__, err)

# ---- Cell 4: A list field with default_factory  (Slide 8 · CLICK 3)
@dataclass
class Conversation:
    config: ModelConfig
    messages: list[Message] = field(default_factory=list)   # a NEW empty list for each conversation


chat = Conversation(ModelConfig(temperature=0.0))
chat.messages.append(Message("system", "You are a Python tutor. Answer in one sentence."))
chat.messages.append(Message("user", "Explain dataclasses."))
other = Conversation(ModelConfig())
print(len(chat.messages), "messages in chat,", len(other.messages), "in other")

# ---- Cell 5: asdict: ready to send as JSON  (Slide 8 · CLICK 4)
import json

print(asdict(Message("user", "hi")))
print(json.dumps(asdict(chat), indent=2))

# ---- Cell 6: Planned mistake: = [] as a default  (Slide 8 · CLICK 5)
try:
    @dataclass
    class BadConversation:
        messages: list[Message] = []
except Exception as err:
    print('planned mistake ->', type(err).__name__, err)

# ---- Cell 7: Send the dataclasses to gemma4:e2b  (Slide 8 · CLICK 6)
import ollama

response = ollama.chat(
    model=chat.config.model,                              # "gemma4:e2b", from the frozen config
    messages=[asdict(m) for m in chat.messages],          # each Message becomes {"role": ..., "content": ...}
    options={"temperature": chat.config.temperature},
)
chat.messages.append(Message("assistant", response.message.content))
print(chat.messages[-1])
