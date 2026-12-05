"""Snippet 8: generators. Plain-Python copy of 08_generators.ipynb: run with  python 08_generators.py"""

# ---- Cell 1: A generator function: yield  (Slide 20 · CLICK 1)
import sys

import ollama

MODEL = "gemma4:e2b"


def stream_reply(prompt):
    stream = ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}],
                         stream=True)
    for chunk in stream:                 # each chunk is one small piece of the answer
        yield chunk.message.content


gen = stream_reply("Explain Python generators in two sentences.")
print(gen)                               # a generator object: nothing has run yet

# ---- Cell 2: Stream it in a for loop  (Slide 20 · CLICK 2)
for piece in stream_reply("Explain Python generators in two sentences."):
    print(piece, end="", flush=True)
print()

# ---- Cell 3: One piece at a time with next()  (Slide 20 · CLICK 3)
gen = stream_reply("Count from one to ten in words.")
print(repr(next(gen)))      # the first piece only
print(repr(next(gen)))      # the second piece
rest = "".join(gen)         # join() pulls every piece that is left
print(repr(rest))

# ---- Cell 4: A used-up generator gives nothing  (Slide 20 · CLICK 3)
print("second loop:", list(gen))

# ---- Cell 5: Lazy means small  (Slide 20 · CLICK 4)
squares_list = [n * n for n in range(1_000_000)]
squares_gen = (n * n for n in range(1_000_000))     # ( ) instead of [ ]
print("list bytes:     ", sys.getsizeof(squares_list))
print("generator bytes:", sys.getsizeof(squares_gen))

# ---- Cell 6: Three small generators  (Slide 21 · CLICK 1 to CLICK 3)
def read_lines(lines):
    for line in lines:
        yield line.strip()


def non_empty(lines):
    return (line for line in lines if line)


def chunk(lines, size):
    batch = []
    for line in lines:
        batch.append(line)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:                     # do not lose the last, smaller batch
        yield batch

# ---- Cell 7: Connect them into a pipeline  (Slide 21 · CLICK 4)
raw = ["Intro to RAG\n", "\n", "Chunking\n", "Embeddings\n", "\n", "Retrieval\n", "Generation\n"]
for c in chunk(non_empty(read_lines(raw)), 2):
    print("chunk:", c)

# ---- Cell 8: Send each chunk to the model  (Slide 21 · CLICK 5)
for c in chunk(non_empty(read_lines(raw)), 2):
    prompt = "Explain these RAG steps in one sentence: " + ", ".join(c)
    answer = ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}]).message.content
    print(f"{c} -> {answer}")
