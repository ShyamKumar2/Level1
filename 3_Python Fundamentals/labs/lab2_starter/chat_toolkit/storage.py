"""Save and load conversations as JSON files."""

import json
from datetime import datetime, timezone
from pathlib import Path


def save_conversation(messages, folder="chats", **metadata):
    """Write messages (plus any extra metadata) to a timestamped JSON file. Return its path."""
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    now = datetime.now(timezone.utc)
    path = folder / f"chat_{now:%Y%m%d_%H%M%S}.json"
    record = {"saved_at": now.isoformat(timespec="seconds"), **metadata, "messages": messages}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
    return path


def load_conversation(path):
    """Read a saved conversation and return its list of messages."""
    with open(path, encoding="utf-8") as f:
        record = json.load(f)
    return record.get("messages", [])
