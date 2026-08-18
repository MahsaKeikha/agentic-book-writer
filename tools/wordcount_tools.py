"""Word count and length helpers."""

from __future__ import annotations

import re


def word_count(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text))


def trim_to_limit(text: str, max_words: int) -> str:
    words = re.findall(r"\S+|\s+", text)
    count = 0
    out = []
    for token in words:
        if token.isspace():
            out.append(token)
            continue
        if count >= max_words:
            break
        out.append(token)
        count += 1
    result = "".join(out).rstrip()
    if word_count(text) > max_words:
        result += "\n\n[trimmed to word limit]"
    return result
