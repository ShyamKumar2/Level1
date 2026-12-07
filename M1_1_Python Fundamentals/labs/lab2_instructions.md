# Lab 2 (about 22 min): organising code

Open the `labs/lab2_starter/` folder in VS Code. It holds a copy of the `chat_toolkit` package from demo 2
and a notebook, `lab2_starter.ipynb`. You change the **.py files** in `chat_toolkit/` and use the
**notebook** to check each step (run its first cell once; `autoreload` picks up your edits).

1. In `chat_toolkit/messages.py`, write a function `trim_history(messages, keep_last=4)`.
   It returns the system message (if the first message is one) plus the last `keep_last` messages.
   Use slicing. Give it a docstring.
2. Run the "Steps 1 and 2" cell in the notebook. It imports `trim_history` and prints the result with `keep_last=2`.
3. In `chat_toolkit/config.py`, make `load_config` raise a `ValueError` if `max_tokens` is not a
   positive whole number. Make a `bad_tokens.json` with `{"model": "demo-model", "max_tokens": -10}`.
4. Run the "Steps 3 and 4" cell: it catches that error with `try` / `except ValueError` and prints a friendly message.
5. In the "Step 5" cell, save the trimmed history with `save_conversation(trimmed, label="lab2")`, which writes a JSON
   file into a `chats/` folder. Load it back with `load_conversation(path)` and print whether it matches (`==`).
   Open the JSON file in VS Code and look at it.

Stretch: write `ask_model(prompt, **settings)` that fails at random (use `random.random() < 0.5` and
`raise ConnectionError("model busy")`). Call it with `**config` in a loop that retries up to 3 times,
stops as soon as it works, and logs each failure with `log.warning`.

A model answer is in `lab2_solution/` (the edited package plus `lab2_solution.ipynb`; `main.py` there runs the same steps as a script).
