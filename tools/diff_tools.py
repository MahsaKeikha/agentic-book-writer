"""Simple textual change summaries."""

from __future__ import annotations

import difflib
from typing import List


def simple_diff_summary(before: str, after: str, context_lines: int = 1) -> str:
    """Unified diff summary for human review."""
    before_lines = before.splitlines()
    after_lines = after.splitlines()
    diff = difflib.unified_diff(
        before_lines,
        after_lines,
        fromfile="before",
        tofile="after",
        lineterm="",
        n=context_lines,
    )
    lines = list(diff)
    if not lines:
        return "No textual changes."
    # Cap length for agent handoff
    if len(lines) > 80:
        lines = lines[:80] + ["... (diff truncated)"]
    return "\n".join(lines)


def changed_line_count(before: str, after: str) -> int:
    sm = difflib.SequenceMatcher(a=before.splitlines(), b=after.splitlines())
    count = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            count += max(i2 - i1, j2 - j1)
    return count
