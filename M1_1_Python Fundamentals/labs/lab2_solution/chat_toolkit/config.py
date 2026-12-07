"""Load and check a model config stored as JSON."""

import json
from pathlib import Path

DEFAULTS = {"model": "demo-model", "temperature": 0.7, "max_tokens": 300}


def load_config(path="config.json"):
    """Read a JSON config file, fill in defaults, and check the values."""
    try:
        text = Path(path).read_text(encoding="utf-8")
        user_config = json.loads(text)
    except FileNotFoundError:
        print(f"No {path} found, using defaults.")
        user_config = {}
    except json.JSONDecodeError as err:
        raise ValueError(f"{path} is not valid JSON: {err}") from err

    config = {**DEFAULTS, **user_config}

    if not 0 <= config["temperature"] <= 2:
        raise ValueError(f"temperature must be between 0 and 2, got {config['temperature']}")
    if not isinstance(config["max_tokens"], int) or config["max_tokens"] <= 0:
        raise ValueError(f"max_tokens must be a positive whole number, got {config['max_tokens']}")
    return config


def build_request(config, messages, **overrides):
    """Combine config, messages and any one-off settings into one request dict."""
    return {**config, **overrides, "messages": messages}
