"""Lab 2: decorators, iterators, generators. Plain-Python copy of lab2_starter.ipynb: run with  python lab2_starter.py"""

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
# TODO 1: write a decorator count_calls that counts how many times a function is called.
#         Store the count on the wrapper as wrapper.calls (start at 0). Use functools.wraps.
def count_calls(func):
    return func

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
# TODO 2: write a decorator factory retry(times) that runs the function again when it raises
#         ConnectionError, up to `times` attempts in total. If the last attempt fails, raise the error.
def retry(times=3):
    def decorator(func):
        return func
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
# TODO 3: write a generator stream_text(prompt) that streams a reply from gemma4:e2b
#         and yields the text of each chunk:
#             stream = ollama.chat(model=MODEL, messages=[...], stream=True)
#             for chunk in stream: ...  chunk.message.content is the text
def stream_text(prompt):
    yield from ()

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
# TODO 4: write a generator batched(items, size) that yields lists of up to `size` items.
#         list(batched([1, 2, 3, 4, 5], 2)) should give [[1, 2], [3, 4], [5]]
# STRETCH: write take_until(stream, stop_word) that yields pieces until one contains stop_word.
def batched(items, size):
    yield from ()

# ---- Cell 9: Check TODO 4  (Slide 23 · CLICK 4)
def t4():
    docs = ["c1", "c2", "c3", "c4", "c5"]
    assert list(batched(docs, 2)) == [["c1", "c2"], ["c3", "c4"], ["c5"]], f"got {list(batched(docs, 2))}"
    assert list(batched(docs[:4], 2)) == [["c1", "c2"], ["c3", "c4"]]
    assert list(batched([], 4)) == []

check("TODO 4 batched", t4)
