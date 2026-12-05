"""Snippet 5: protocols. Plain-Python copy of 05_protocols.ipynb: run with  python 05_protocols.py"""

# ---- Cell 1: Describe the shape: a Protocol  (Slide 10 · CLICK 1)
from typing import Protocol

MODEL = "gemma4:e2b"


class ChatModel(Protocol):
    def complete(self, prompt: str) -> str: ...

# ---- Cell 2: A model with no parent class: the ollama package  (Slide 10 · CLICK 2)
import ollama


class OllamaModel:                  # does not inherit from anything
    def __init__(self, model: str) -> None:
        self.model = model

    def complete(self, prompt: str) -> str:
        response = ollama.chat(model=self.model, messages=[{"role": "user", "content": prompt}])
        return response.message.content

# ---- Cell 3: A second, unrelated class: plain HTTP  (Slide 10 · CLICK 3)
import httpx                        # installed together with ollama


class OllamaHTTPModel:              # a totally separate class
    def __init__(self, model: str, url: str = "http://localhost:11434/api/chat") -> None:
        self.model = model
        self.url = url

    def complete(self, prompt: str) -> str:
        body = {"model": self.model, "stream": False,
                "messages": [{"role": "user", "content": prompt}]}
        reply = httpx.post(self.url, json=body, timeout=120)
        reply.raise_for_status()                    # turn a 404 or 500 into an error
        return reply.json()["message"]["content"]

# ---- Cell 4: One function works with both  (Slide 10 · CLICK 4)
def ask(model: ChatModel, question: str) -> str:
    return model.complete(question)


for m in [OllamaModel(MODEL), OllamaHTTPModel(MODEL)]:
    print(f"--- {type(m).__name__}")
    print(ask(m, "In one sentence, why do Python protocols help?"))

# ---- Cell 5: Planned mistake: something that is not a ChatModel  (Slide 10 · CLICK 5)
try:
    class Calculator:
        def add(self, a: int, b: int) -> int:
            return a + b


    ask(Calculator(), "hi")
except Exception as err:
    print('planned mistake ->', type(err).__name__, err)

# ---- Cell 6: mypy catches it before you run anything  (Slide 10 · CLICK 5)
import subprocess, sys

def run_mypy(filename):
    """Run the mypy type checker on a file and print what it says."""
    try:
        import mypy  # noqa: F401
    except ImportError:
        print("mypy is not installed. In the terminal run:  pip install mypy")
        return
    result = subprocess.run([sys.executable, "-m", "mypy", "--no-color-output", "--no-error-summary", filename], capture_output=True, text=True)
    print(result.stdout or result.stderr)

code = '''from typing import Protocol

class ChatModel(Protocol):
    def complete(self, prompt: str) -> str: ...

class Calculator:
    def add(self, a: int, b: int) -> int:
        return a + b

def ask(model: ChatModel, question: str) -> str:
    return model.complete(question)

ask(Calculator(), "hi")
'''
with open("protocol_check.py", "w") as f:
    f.write(code)

run_mypy("protocol_check.py")
