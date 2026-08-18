"""Project memory: file-backed short-term and long-term stores for the book."""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional
from collections import deque

from config import (
    OUTLINE_PATH, STYLE_GUIDE_PATH, GLOSSARY_PATH,
    RESEARCH_LOG_PATH, CHAPTERS_DIR, NOTES_DIR,
)


@dataclass
class MemoryItem:
    key: str
    content: str
    kind: str = "note"  # note | decision | term | section_summary
    chapter_id: Optional[str] = None
    meta: Dict[str, Any] = field(default_factory=dict)


class ProjectMemory:
    """
    Long-term memory lives in files (outline, glossary, chapters, notes).
    Short-term memory is an in-process buffer for the current chapter run.
    """

    def __init__(self, working_capacity: int = 40):
        self.working: deque[str] = deque(maxlen=working_capacity)
        self._store: Dict[str, MemoryItem] = {}

    # ----- short-term -----
    def push_working(self, text: str) -> None:
        self.working.append(text)

    def working_context(self) -> str:
        return "\n".join(self.working)

    # ----- long-term (files) -----
    def read_outline(self) -> str:
        return OUTLINE_PATH.read_text(encoding="utf-8") if OUTLINE_PATH.exists() else ""

    def read_style_guide(self) -> str:
        return STYLE_GUIDE_PATH.read_text(encoding="utf-8") if STYLE_GUIDE_PATH.exists() else ""

    def read_glossary(self) -> str:
        return GLOSSARY_PATH.read_text(encoding="utf-8") if GLOSSARY_PATH.exists() else ""

    def read_chapter(self, chapter_id: str) -> str:
        path = CHAPTERS_DIR / f"{chapter_id}.md"
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def write_chapter(self, chapter_id: str, content: str) -> Path:
        CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)
        path = CHAPTERS_DIR / f"{chapter_id}.md"
        path.write_text(content, encoding="utf-8")
        return path

    def read_section_notes(self, chapter_id: str, section_id: str) -> str:
        path = NOTES_DIR / f"{chapter_id}_{section_id}.md"
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def write_section_notes(self, chapter_id: str, section_id: str, content: str) -> Path:
        NOTES_DIR.mkdir(parents=True, exist_ok=True)
        path = NOTES_DIR / f"{chapter_id}_{section_id}.md"
        path.write_text(content, encoding="utf-8")
        return path

    def append_research_log(self, entry: str) -> None:
        RESEARCH_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with RESEARCH_LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(entry.rstrip() + "\n")

    # ----- key-value episodic store -----
    def remember(self, item: MemoryItem) -> None:
        self._store[item.key] = item

    def recall(self, key: str) -> Optional[MemoryItem]:
        return self._store.get(key)

    def recall_by_chapter(self, chapter_id: str) -> List[MemoryItem]:
        return [m for m in self._store.values() if m.chapter_id == chapter_id]

    def export_store(self, path: Path) -> None:
        data = {k: asdict(v) for k, v in self._store.items()}
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load_store(self, path: Path) -> None:
        if not path.exists():
            return
        data = json.loads(path.read_text(encoding="utf-8"))
        self._store = {k: MemoryItem(**v) for k, v in data.items()}
