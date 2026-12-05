"""Snippet 0: check that Ollama and gemma4:e2b are ready. Plain-Python copy of 00_ollama_setup.ipynb: run with  python 00_ollama_setup.py"""

# ---- Cell 1: Import the ollama package  (Slide 2 · CLICK 3)
from importlib.metadata import version

import ollama

MODEL = "gemma4:e2b"
print("ollama Python package", version("ollama"))

# ---- Cell 2: List the models Ollama has on this machine  (Slide 2 · CLICK 3)
for m in ollama.list().models:
    print(f"{m.model:30} {m.size / 1e9:.1f} GB")

# ---- Cell 3: Send the first real chat request  (Slide 2 · CLICK 4)
response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user", "content": "In one sentence, what is a Python class?"}],
)
print(response.message.content)

# ---- Cell 4: Planned mistake: a model name that is not downloaded  (Slide 2 · CLICK 4)
try:
    ollama.chat(model="gemma4:e2b-typo", messages=[{"role": "user", "content": "hi"}])
except Exception as err:
    print('planned mistake ->', type(err).__name__, err)
