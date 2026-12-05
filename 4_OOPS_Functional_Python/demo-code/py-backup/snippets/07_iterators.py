"""Snippet 7: iterables and iterators. Plain-Python copy of 07_iterators.ipynb: run with  python 07_iterators.py"""

# ---- Cell 1: iter() and next() by hand  (Slide 19 · CLICK 1)
roles = ["system", "user", "assistant"]
it = iter(roles)        # ask the list for an iterator
print(next(it))
print(next(it))
print(next(it))

# ---- Cell 2: Planned mistake: asking for one more  (Slide 19 · CLICK 1)
try:
    next(it)
except Exception as err:
    print('planned mistake ->', type(err).__name__, err)

# ---- Cell 3: Make your own class loopable  (Slide 19 · CLICK 2)
class ChatHistory:
    def __init__(self):
        self._messages = []

    def add(self, role, content):
        self._messages.append({"role": role, "content": content})

    def __len__(self):
        return len(self._messages)

    def __iter__(self):
        return iter(self._messages)    # hand out the list's iterator

# ---- Cell 4: Now a for loop works on it  (Slide 19 · CLICK 3)
history = ChatHistory()
history.add("system", "You are a Python tutor. Answer in one sentence.")
history.add("user", "What does iter() do?")

print(len(history), "messages")
for msg in history:
    print(f"  {msg['role']}: {msg['content']}")

# ---- Cell 5: list(history) is exactly what ollama.chat wants  (Slide 19 · CLICK 3)
import ollama

response = ollama.chat(model="gemma4:e2b", messages=list(history))   # list() loops over __iter__
history.add("assistant", response.message.content)
for msg in history:
    print(f"  {msg['role']}: {msg['content']}")

# ---- Cell 6: Extra: a hand-written iterator for batches  (Slide 19 · CLICK 4)
class Batches:
    """Hands out lists of `size` items, e.g. document chunks for an embeddings call."""

    def __init__(self, items, size):
        self.items, self.size, self.pos = items, size, 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.pos >= len(self.items):
            raise StopIteration
        batch = self.items[self.pos:self.pos + self.size]
        self.pos += self.size
        return batch


docs = [f"chunk_{i}" for i in range(1, 8)]
for batch in Batches(docs, 3):
    print("embed batch:", batch)
