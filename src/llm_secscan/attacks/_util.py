from __future__ import annotations


def excerpt(text: str, limit: int = 400) -> str:
    text = text.replace("\n", " ").strip()
    if len(text) <= limit:
        return text
    return text[:limit] + "..."
