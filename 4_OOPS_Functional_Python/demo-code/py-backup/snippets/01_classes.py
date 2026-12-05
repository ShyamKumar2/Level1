"""Snippet 1: classes and instances. Plain-Python copy of 01_classes.ipynb: run with  python 01_classes.py"""

# ---- Cell 1: Build the ChatMessage class  (Slide 4 · CLICK 1 to CLICK 3)
class ChatMessage:
    VALID_ROLES = ("system", "user", "assistant")   # class attribute: shared by every message

    def __init__(self, role, content):
        if role not in self.VALID_ROLES:
            raise ValueError(f"Unknown role: {role!r}")
        self.role = role            # instance attribute: each message has its own
        self.content = content

    def word_count(self):           # a method: a function that belongs to the class
        return len(self.content.split())

# ---- Cell 2: Make two messages and use them  (Slide 4 · CLICK 4)
hello = ChatMessage("user", "What is RAG?")
reply = ChatMessage("assistant", "RAG looks up documents and adds them to the prompt.")

print(hello.role, hello.word_count())
print(reply.role, reply.word_count())
print("Same class, different data:", hello.content, "|", reply.content)

# ---- Cell 3: Planned mistake: a role that is not allowed  (Slide 4 · CLICK 4)
try:
    robot = ChatMessage("robot", "beep")
except Exception as err:
    print('planned mistake ->', type(err).__name__, err)

# ---- Cell 4: Add a property, __repr__ and to_dict  (Slide 5 · CLICK 1 and CLICK 2)
class ChatMessage:
    VALID_ROLES = ("system", "user", "assistant")

    def __init__(self, role, content):
        if role not in self.VALID_ROLES:
            raise ValueError(f"Unknown role: {role!r}")
        self.role = role
        self.content = content

    def word_count(self):
        return len(self.content.split())

    @property
    def is_from_user(self):          # read it like an attribute: no ()
        return self.role == "user"

    def __repr__(self):              # how the object prints
        return f"ChatMessage({self.role!r}, {self.content!r})"

    def to_dict(self):               # the shape ollama.chat expects
        return {"role": self.role, "content": self.content}


hello = ChatMessage("user", "What is RAG?")
print(hello.is_from_user)     # no brackets
print(hello)                  # Python calls __repr__ for us
print(hello.to_dict())

# ---- Cell 5: Why we want __eq__: two equal messages are not ==  (Slide 5 · CLICK 3)
a = ChatMessage("user", "hi")
b = ChatMessage("user", "hi")
print("Same data?", a.role == b.role and a.content == b.content)
print("a == b ?", a == b)      # False: without __eq__, == asks "is it the very same object?"

# ---- Cell 6: Send ChatMessage objects to gemma4:e2b  (Slide 5 · CLICK 4)
import ollama

MODEL = "gemma4:e2b"    # the local model you downloaded with:  ollama pull gemma4:e2b

history = [
    ChatMessage("system", "You are a Python tutor. Answer in one short sentence."),
    ChatMessage("user", "What is a class?"),
]
response = ollama.chat(model=MODEL, messages=[m.to_dict() for m in history])

answer = ChatMessage("assistant", response.message.content)   # wrap the reply in our own class
history.append(answer)
print(answer)
print(answer.word_count(), "words |", len(history), "messages in history")
