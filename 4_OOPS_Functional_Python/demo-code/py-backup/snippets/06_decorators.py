"""Snippet 6: functions as objects and decorators. Plain-Python copy of 06_decorators.ipynb: run with  python 06_decorators.py"""

# ---- Cell 1: A function is an object: store it in a variable  (Slide 15 · CLICK 1)
f = len               # no brackets: we store the function itself, we do not call it
print(f("abc"))       # now call it through the new name
print(f)

# ---- Cell 2: Functions in a dict  (Slide 15 · CLICK 2)
tools = {"count": len, "upper": str.upper}
print(tools["upper"]("hi"))
print(tools["count"]("hello"))

# ---- Cell 3: A function that returns a function (a closure)  (Slide 15 · CLICK 3)
def make_system_prompt(role):
    def build(question):
        return f"You are a {role}. {question}"    # build remembers role
    return build                                   # return the function, do not call it


as_tutor = make_system_prompt("Python tutor")
print(as_tutor("What is a closure?"))
print(make_system_prompt("SQL expert")("What is a JOIN?"))

# ---- Cell 4: The timer decorator  (Slide 16 · CLICK 1 and CLICK 2)
import functools
import time

import ollama

MODEL = "gemma4:e2b"


def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)      # the real call
        took = time.perf_counter() - start
        print(f"{func.__name__} took {took:.3f}s")
        return result
    return wrapper

# ---- Cell 5: Use it with @timer  (Slide 16 · CLICK 3)
@timer
def call_llm(prompt):
    response = ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}])
    return response.message.content


print(call_llm("What is a decorator? One sentence."))

# ---- Cell 6: The same thing without @  (Slide 16 · CLICK 4)
def summarise(text):
    prompt = f"Summarise in at most eight words: {text}"
    return ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}]).message.content


summarise = timer(summarise)             # exactly what @timer does for you
print(summarise("Decorators wrap a function in another function, so you can add timing, "
                "logging or retries without changing the function itself."))

# ---- Cell 7: Why functools.wraps matters  (Slide 16 · CLICK 6)
def timer_without_wraps(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper


@timer_without_wraps
def count_tokens(text):
    """Rough token count: one token per word."""
    return len(text.split())


print("with wraps:   ", call_llm.__name__)
print("without wraps:", count_tokens.__name__, "<- the real name is lost")

# ---- Cell 8: Planned mistake: forgetting return wrapper  (Slide 16 · CLICK 6)
try:
    def broken_timer(func):
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        # oops: no "return wrapper"


    @broken_timer
    def ping():
        return "pong"


    ping()
except Exception as err:
    print('planned mistake ->', type(err).__name__, err)

# ---- Cell 9: The retry decorator factory  (Slide 17 · CLICK 1 and CLICK 2)
import httpx

NETWORK_ERRORS = (ConnectionError, httpx.ConnectError)   # "Ollama is not reachable"


def retry(times=3, delay=0.5):
    """retry(...) takes settings and returns the real decorator."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except NETWORK_ERRORS as err:
                    print(f"  attempt {attempt} failed: {err}")
                    if attempt == times:
                        raise                       # out of attempts: give up
                    time.sleep(delay * attempt)     # wait a little longer each time
        return wrapper
    return decorator

# ---- Cell 10: Use @retry on a real call  (Slide 17 · CLICK 3 and CLICK 4)
@timer
@retry(times=3)
def ask_llm(prompt, host="http://localhost:11434"):
    client = ollama.Client(host=host)
    return client.chat(model=MODEL, messages=[{"role": "user", "content": prompt}]).message.content


print(ask_llm("What is a decorator? One sentence."))

# ---- Cell 11: Planned mistake: Ollama is not reachable  (Slide 17 · CLICK 5)
try:
    ask_llm("hi", host="http://localhost:11999")
except Exception as err:
    print('planned mistake ->', type(err).__name__, err)
