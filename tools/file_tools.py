"""File read/write tools."""

from __future__ import annotations

from pathlib import Path
from typing import List

from config import CHAPTERS_DIR, NOTES_DIR, BOOK_ROOT


def read_file(path: str | Path) -> str:
    p = Path(path)
    if not p.is_absolute():
        p = BOOK_ROOT / p
    if not p.exists():
        return ""
    return p.read_text(encoding="utf-8")


def write_file(path: str | Path, content: str) -> str:
    p = Path(path)
    if not p.is_absolute():
        p = BOOK_ROOT / p
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return str(p)


def append_file(path: str | Path, content: str) -> str:
    p = Path(path)
    if not p.is_absolute():
        p = BOOK_ROOT / p
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(content)
        if not content.endswith("\n"):
            f.write("\n")
    return str(p)


def list_chapters() -> List[str]:
    CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)
    return sorted(p.stem for p in CHAPTERS_DIR.glob("*.md"))
