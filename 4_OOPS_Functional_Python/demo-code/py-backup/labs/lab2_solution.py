"""Lab 2 model answer. Plain-Python copy of lab2_solution.ipynb: run with  python lab2_solution.py"""

# ---- Cell 1: Setup: run this first  (Slide 23 · CLICK 5)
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


import functools
import time
from collections.abc import Iterable, Iterator

import ollama

MODEL = "gemma4:e2b"

# ---- Cell 2: TODO 1 · decorator  (Slide 23 · CLICK 1)
def count_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return func(*args, **kwargs)
    wrapper.calls = 0
    return wrapper

# ---- Cell 3: Check TODO 1  (Slide 23 · CLICK 1)
def t1():
    @count_calls
    def ask(prompt):
        """Stand-in for a model call: we only count calls here."""
        return prompt.upper()

    for p in ["a", "bb", "ccc"]:
        ask(p)
    assert hasattr(ask, "calls"), "ask.calls does not exist yet"
    assert ask.calls == 3, f"ask.calls should be 3, got {ask.calls}"
    assert ask.__name__ == "ask", "did you use functools.wraps?"

check("TODO 1 count_calls", t1)

# ---- Cell 4: TODO 2 · decorator factory  (Slide 23 · CLICK 2)
def retry(times=3):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except ConnectionError:
                    if attempt == times:
                        raise
        return wrapper
    return decorator

# ---- Cell 5: Check TODO 2  (Slide 23 · CLICK 2)
def t2():
    attempts = []

    @retry(times=3)
    def unstable():
        attempts.append(1)
        if len(attempts) < 3:
            raise ConnectionError("Failed to connect to Ollama")
        return "ok"

    assert unstable() == "ok" and len(attempts) == 3, "should succeed on the 3rd attempt"

    @retry(times=2)
    def always_down():
        raise ConnectionError("Failed to connect to Ollama")

    try:
        always_down()
    except ConnectionError:
        return
    raise AssertionError("after the last attempt the error should be raised again")

check("TODO 2 retry", t2)

# ---- Cell 6: TODO 3 · generator  (Slide 23 · CLICK 3)
def stream_text(prompt: str) -> Iterator[str]:
    stream = ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}], stream=True)
    for chunk in stream:
        yield chunk.message.content

# ---- Cell 7: Check TODO 3  (Slide 23 · CLICK 3)
def t3():
    gen = stream_text("Name three Python keywords.")
    assert isinstance(gen, Iterator), "use yield so this is a generator"
    pieces = list(gen)
    print("  pieces:", len(pieces), "| text:", "".join(pieces)[:80])
    assert len(pieces) > 1, "a stream should give more than one piece"
    assert all(isinstance(p, str) for p in pieces), "yield the text (chunk.message.content), not the chunk"

check("TODO 3 stream_text", t3)

# ---- Cell 8: TODO 4 · generator  (Slide 23 · CLICK 4)
def batched(items: Iterable[str], size: int) -> Iterator[list[str]]:
    batch: list[str] = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


def take_until(stream: Iterable[str], stop_word: str) -> Iterator[str]:
    for piece in stream:
        if stop_word in piece:
            return
        yield piece


print("stretch:", "".join(take_until(["The ", "answer ", "is ", "42", ". ", "STOP", " extra"], "STOP")))

# ---- Cell 9: Check TODO 4  (Slide 23 · CLICK 4)
def t4():
    docs = ["c1", "c2", "c3", "c4", "c5"]
    assert list(batched(docs, 2)) == [["c1", "c2"], ["c3", "c4"], ["c5"]], f"got {list(batched(docs, 2))}"
    assert list(batched(docs[:4], 2)) == [["c1", "c2"], ["c3", "c4"]]
    assert list(batched([], 4)) == []

check("TODO 4 batched", t4)
