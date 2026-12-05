"""Snippet 4: inheritance. Plain-Python copy of 04_inheritance.ipynb: run with  python 04_inheritance.py"""

# ---- Cell 1: The parent class  (Slide 9 · CLICK 1)
import ollama

MODEL = "gemma4:e2b"    # the local model you downloaded with:  ollama pull gemma4:e2b


class BaseLLMClient:
    def __init__(self, model):
        self.model = model
        self.calls = 0

    def complete(self, prompt):
        self.calls += 1
        return self._generate(prompt)

    def _generate(self, prompt):
        raise NotImplementedError("Each client must write its own _generate")

# ---- Cell 2: Planned mistake: using the parent on its own  (Slide 9 · CLICK 1)
try:
    BaseLLMClient(MODEL).complete("hi")
except Exception as err:
    print('planned mistake ->', type(err).__name__, err)

# ---- Cell 3: A child: OllamaClient  (Slide 9 · CLICK 2)
class OllamaClient(BaseLLMClient):
    def _generate(self, prompt):
        response = ollama.chat(model=self.model,
                               messages=[{"role": "user", "content": prompt}])
        return response.message.content


client = OllamaClient(MODEL)
print(client.complete("What is a token? One sentence."))
print("calls:", client.calls)      # counted by the PARENT's complete()

# ---- Cell 4: A grandchild: TutorClient with super()  (Slide 9 · CLICK 3)
class TutorClient(OllamaClient):
    def __init__(self, model, level):
        super().__init__(model)          # run the parent's __init__ first
        self.level = level

    def _generate(self, prompt):
        guided = f"Explain for a {self.level} learner, in two sentences: {prompt}"
        return super()._generate(guided)   # reuse the parent's call to Ollama


tutor = TutorClient(MODEL, "beginner")
print(tutor.complete("What is a token?"))

# ---- Cell 5: One loop, any client  (Slide 9 · CLICK 4)
clients = [OllamaClient(MODEL), TutorClient(MODEL, "beginner")]
for c in clients:
    print(f"--- {type(c).__name__}")
    print(c.complete("What is an embedding?"))

print(isinstance(tutor, BaseLLMClient))   # True: a TutorClient IS a BaseLLMClient
