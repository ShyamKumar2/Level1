"""Lab 2 model answer (builds on live demo 2).

Run it from the lab2_solution folder with:  python main.py
"""

import logging
import random

from chat_toolkit.config import build_request, load_config
from chat_toolkit.messages import build_message, count_words, filter_by_role, trim_history
from chat_toolkit.storage import load_conversation, save_conversation

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(message)s")
log = logging.getLogger(__name__)


def ask_model(prompt, **settings):
    """Pretend model call that fails half the time."""
    if random.random() < 0.5:
        raise ConnectionError("model busy")
    return f"Answer to: {prompt} (settings: {settings})"


def main():
    config = load_config("config.json")
    log.info("Loaded config: %s", config)

    messages = [
        build_message("system", "You are a friendly Python tutor."),
        build_message("user", "What is a function?"),
        build_message("assistant", "A named, reusable block of code."),
        build_message("user", "Why use modules?"),
    ]
    print("Total words:", count_words(messages))
    print("User questions:", [m["content"] for m in filter_by_role(messages)])

    request = build_request(config, messages, temperature=0.0, stream=False)
    print("Request keys:", list(request), "| temperature:", request["temperature"])

    try:
        build_message("robot", "beep")
    except ValueError as err:
        log.warning("Caught a mistake: %s", err)

    try:
        load_config("bad_config.json")
    except ValueError as err:
        log.error("Config problem: %s", err)

    # Steps 1-2: trim the history
    trimmed = trim_history(messages, keep_last=2)
    print("Trimmed:", [m["role"] for m in trimmed])

    # Steps 3-4: reject a bad max_tokens and catch it
    try:
        load_config("bad_tokens.json")
    except ValueError as err:
        print("Sorry, your config needs fixing:", err)

    # Step 5: save the trimmed chat, load it back, check it
    path = save_conversation(trimmed, label="lab2", model=config["model"])
    log.info("Saved %d messages to %s", len(trimmed), path)
    reloaded = load_conversation(path)
    print("Round trip OK:", reloaded == trimmed)

    # Stretch: retry a flaky call, passing settings through with **
    for attempt in range(1, 4):
        try:
            print(ask_model("What is Python?", **config))
            break
        except ConnectionError as err:
            log.warning("Attempt %d failed: %s", attempt, err)
    else:
        log.error("Gave up after 3 attempts.")


if __name__ == "__main__":
    main()
