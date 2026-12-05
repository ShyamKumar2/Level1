# OOP and functional Python: demo code (v3, real local model)

Every model call in this folder goes to **gemma4:e2b**, running on your own computer through **Ollama**. No API key, no cost.

## One-time setup (Mac)

1. Install the Ollama app from https://ollama.com/download and open it (its icon appears in the menu bar).
2. In the terminal, download the model (several GB, do it on a good connection):
   `ollama pull gemma4:e2b`
3. In the course venv:
   `pip install ollama nbclient ipykernel mypy`
4. Open `snippets/00_ollama_setup.ipynb` and run its cells. Cell 2 must list `gemma4:e2b`, and Cell 3 must print a real answer.

Python 3.10 or newer. `httpx` is installed together with `ollama` (two classes use it directly). `mypy` is only for two cells; without it they print a hint.

## Running the notebooks

**VS Code (recommended):** install the *Python* and *Jupyter* extensions, open the `demo-code` folder, open a notebook and pick your
course venv as the kernel (top right, "Select Kernel"). Run one cell with **Shift+Enter**. If VS Code offers to install `ipykernel`, say yes.

Every code cell starts with a `# Cell n` comment, and each step has a heading that names the slide and click (e.g. *Slide 8 · CLICK 2*).
The script and speaker notes say when to run a cell, e.g. `[RUN: 03_dataclasses.ipynb, cells 2–3]`. Run top to bottom and Jupyter's `In [n]`
matches the cell number.

- Cells whose heading starts with **Planned mistake** (tag `raises-exception`) fail on purpose: read the error together.
- Cells that talk to gemma4:e2b (tag `llm`, marked *Talks to gemma4:e2b* in the heading) are shipped **with empty output**, because the
  answer must come from your own model. Run `python run_all.py --save` once to fill them in with what your model says.
- The model words its answers differently every run, so pupils' outputs will not match each other or the slides.
- The first call after Ollama starts can be slow while the model loads into memory.

## What is where

| File | Slides | What it shows |
|---|---|---|
| `snippets/00_ollama_setup.ipynb` | 2 | the ollama package, `ollama.list()`, a first `ollama.chat()` call, a 404 for a wrong model name |
| `snippets/01_classes.ipynb` | 4, 5 | class, `__init__`, self, methods, `@property`, `__repr__`, `to_dict()`, sending ChatMessage objects to the model |
| `snippets/02_typing.ipynb` | 6 | hints, `Literal`, `X \| None` with real model sizes from Ollama, mypy catches a bad call |
| `snippets/03_dataclasses.ipynb` | 8 | `@dataclass`, a frozen `ModelConfig`, `default_factory`, `asdict` into `ollama.chat` |
| `snippets/04_inheritance.ipynb` | 9 | `BaseLLMClient` → `OllamaClient` → `TutorClient`, `super()` |
| `snippets/05_protocols.ipynb` | 10 | `Protocol`; `OllamaModel` (ollama package) and `OllamaHTTPModel` (plain HTTP with httpx) both fit |
| `snippets/06_decorators.ipynb` | 15, 16, 17 | functions as objects, closures, `@timer` on model calls, `functools.wraps`, `@retry` on connection errors |
| `snippets/07_iterators.ipynb` | 19 | `iter`/`next`, StopIteration, `__iter__`, `list(history)` into `ollama.chat`, a hand-written iterator |
| `snippets/08_generators.ipynb` | 20, 21 | `yield`, streaming a real answer (`stream=True`), one-use generators, lazy memory, a chunking pipeline feeding the model |
| `demo1_chat_models.ipynb` | 12 | Live demo 1: `OllamaModel`, `JSONModel` (`format="json"`), `Conversation`, a `LoggingModel` |
| `demo2_streaming.ipynb` | 22 | Live demo 2: `@retry` + `@timed`, a streamed answer with a piece budget, a wrong-port planned mistake |
| `labs/lab1_starter.ipynb`, `lab1_solution.ipynb` | 13, 14 | Lab 1: four TODO cells, each with a check cell (TODO 3 and 4 call the model) |
| `labs/lab2_starter.ipynb`, `lab2_solution.ipynb` | 23 | Lab 2: four TODO cells + stretch (TODO 3 streams from the model) |
| `py-backup/` | | the same code as plain `.py` scripts, in case notebooks are not available |

## Before class

With the Ollama app running, run `python run_all.py --save` from this folder. It first checks that Ollama is running and that
gemma4:e2b is downloaded, then runs every notebook top to bottom and should end with `15/15 ran cleanly`
(starter notebooks print FAIL lines: that is expected, they are empty). `--save` stores your model's real answers in the notebooks;
starters stay empty. Without nbclient it runs the `.py` backups instead.

If you see `Failed to connect to Ollama`, the Ollama app is not running. If you see `model 'gemma4:e2b' not found`, run `ollama pull gemma4:e2b`.
