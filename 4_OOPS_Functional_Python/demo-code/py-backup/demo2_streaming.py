"""Live demo 2: retry plus streaming. Plain-Python copy of demo2_streaming.ipynb: run with  python demo2_streaming.py"""

# ---- Cell 1: The two decorators: retry and timed  (Slide 22 · CLICK 1)
import functools
import itertools
import time
from collections.abc import Iterator
from dataclasses import dataclass

import httpx
import ollama

MODEL = "gemma4:e2b"
NETWORK_ERRORS = (ConnectionError, httpx.ConnectError)


def retry(times: int = 3, delay: float = 0.5):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except NETWORK_ERRORS as err:
                    print(f"[retry] attempt {attempt}/{times} failed: {err}")
                    if attempt == times:
                        raise
                    time.sleep(delay * attempt)
        return wrapper
    return decorator


def timed(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"[timed] {func.__name__}: {time.perf_counter() - start:.2f}s")
        return result
    return wrapper

# ---- Cell 2: connect(): open a real stream, retry if Ollama is not reachable  (Slide 22 · CLICK 2)
@retry(times=3)
def connect(prompt: str, host: str = "http://localhost:11434") -> Iterator[str]:
    client = ollama.Client(host=host)
    stream = client.chat(model=MODEL, messages=[{"role": "user", "content": prompt}],
                         stream=True)
    first = next(stream)        # streams are lazy: the request really happens HERE
    return (c.message.content for c in itertools.chain([first], stream))

# ---- Cell 3: A piece budget: a generator that wraps a generator  (Slide 22 · CLICK 3)
def limit_pieces(stream: Iterator[str], max_pieces: int) -> Iterator[str]:
    for count, piece in enumerate(stream, start=1):
        yield piece
        if count >= max_pieces:
            yield " [...cut at budget]"
            return

# ---- Cell 4: ask(): collect the stream into a dataclass  (Slide 22 · CLICK 4)
@dataclass
class StreamResult:
    text: str
    pieces: int


@timed
def ask(prompt: str, max_pieces: int = 60, host: str = "http://localhost:11434") -> StreamResult:
    parts = []
    for piece in limit_pieces(connect(prompt, host=host), max_pieces):
        print(piece, end="", flush=True)
        parts.append(piece)
    print()
    return StreamResult("".join(parts).strip(), len(parts))

# ---- Cell 5: Run it  (Slide 22 · CLICK 5)
result = ask("Explain Python generators to a beginner in three sentences.")
print(result.pieces, "pieces received")

# ---- Cell 6: Try a smaller budget  (Slide 22 · CLICK 6)
result = ask("Explain Python generators to a beginner in three sentences.", max_pieces=10)
print(result)

# ---- Cell 7: Planned mistake: Ollama is not reachable  (Slide 22 · CLICK 7)
try:
    ask("Will this work?", host="http://localhost:11999")
except Exception as err:
    print('planned mistake ->', type(err).__name__, err)
