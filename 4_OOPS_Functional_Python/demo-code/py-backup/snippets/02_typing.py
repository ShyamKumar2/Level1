"""Snippet 2: type hints. Plain-Python copy of 02_typing.ipynb: run with  python 02_typing.py"""

# ---- Cell 1: Literal and a simple hinted function  (Slide 6 · CLICK 2)
from typing import Literal

Role = Literal["system", "user", "assistant"]   # only these three strings are allowed


def count_words(text: str) -> int:
    return len(text.split())


print(count_words("Type hints are labels for humans and tools"))

# ---- Cell 2: A value or nothing: float | None  (Slide 6 · CLICK 3)
def find_size(name: str, sizes: dict[str, float]) -> float | None:
    """Return the size in GB of a downloaded model, or None if it is not downloaded."""
    return sizes.get(name)

# ---- Cell 3: Use it with the real list from Ollama  (Slide 6 · CLICK 3)
import ollama

sizes = {m.model: m.size / 1e9 for m in ollama.list().models}   # {"gemma4:e2b": 7.2, ...}
print(find_size("gemma4:e2b", sizes))
print(find_size("llama-400b", sizes))      # not downloaded, so None

# ---- Cell 4: Hints on a function that builds a message  (Slide 6 · CLICK 4)
def make_message(role: Role, content: str) -> dict[str, str]:
    return {"role": role, "content": content}


print(make_message("user", "hi"))

# ---- Cell 5: Surprise: Python runs the wrong call anyway  (Slide 6 · CLICK 4)
print(make_message("robot", 42))

# ---- Cell 6: Ask mypy to check the same code  (Slide 6 · CLICK 5)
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

code = '''from typing import Literal
Role = Literal["system", "user", "assistant"]

def make_message(role: Role, content: str) -> dict[str, str]:
    return {"role": role, "content": content}

make_message("robot", 42)
'''
with open("typing_check.py", "w") as f:
    f.write(code)

run_mypy("typing_check.py")
