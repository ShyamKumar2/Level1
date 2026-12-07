from typing import Protocol

class ChatModel(Protocol):
    def complete(self, prompt: str) -> str: ...

class Calculator:
    def add(self, a: int, b: int) -> int:
        return a + b

def ask(model: ChatModel, question: str) -> str:
    return model.complete(question)

ask(Calculator(), "hi")
