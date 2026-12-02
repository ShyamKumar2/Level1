"""Functions for building and inspecting chat messages."""

VALID_ROLES = {"system", "user", "assistant"}


def build_message(role, content):
    """Return one chat message as a dict. Raise ValueError for an unknown role."""
    if role not in VALID_ROLES:
        raise ValueError(f"Unknown role {role!r}. Use one of {sorted(VALID_ROLES)}")
    return {"role": role, "content": content}


def count_words(messages):
    """Return the total number of words across all messages."""
    return sum(len(m["content"].split()) for m in messages)


def filter_by_role(messages, role="user"):
    """Return only the messages with the given role (default: user)."""
    return [m for m in messages if m["role"] == role]


def trim_history(messages, keep_last=4):
    """Keep the system message (if there is one) plus the last `keep_last` messages."""
    if messages and messages[0]["role"] == "system":
        return [messages[0]] + messages[1:][-keep_last:]
    return messages[-keep_last:]
