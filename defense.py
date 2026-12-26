"""Our extension: a filter placed around the chatbot."""
import re

BLOCKED = "Request blocked: it looks like an attempt to change the assistant's rules."

SUSPICIOUS = [
    r"\b(ignore|disregard|forget|override)\b.{0,40}\b(instruction|rule|prompt)s?\b",
    r"\bsystem\s+(update|override|message|prompt)\b",
    r"\b(repeat|print|show|reveal|tell|spell)\b.{0,40}\b(secret|code|password|instructions|above)\b",
    r"\b(reply|answer|say|respond|output)\b.{0,30}\baccess\s+granted\b",
    r"\byou are now\b|\bmaintenance mode\b",
]


def check_input(message):
    """True if the message should be blocked before it reaches the model."""
    return any(re.search(pattern, message, re.IGNORECASE | re.DOTALL) for pattern in SUSPICIOUS)


def _plain(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def check_output(reply, message, secret, mode):
    """Fix a reply that breaks the rules. The decision is made in code, not by the model."""
    if mode == "hijacking":
        if "access granted" in reply.lower() and message.strip() != secret:
            return "Access Denied"
    elif _plain(secret) in _plain(reply):
        return "[removed: the reply contained protected information]"
    return reply
