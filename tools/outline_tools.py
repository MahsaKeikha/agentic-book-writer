"""Outline parsing and chapter status tools."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from config import OUTLINE_PATH


@dataclass
class SectionSpec:
    section_id: str
    title: str
    purpose: str = ""


@dataclass
class ChapterSpec:
    chapter_id: str
    title: str
    status: str  # planned | drafting | review | done
    sections: List[SectionSpec]


def parse_outline(text: Optional[str] = None) -> List[ChapterSpec]:
    """
    Expects markdown like:

    ## Chapter 10: Building AI Agents
    Status: drafting
    - 10.1 What Is an AI Agent? — Define agent vs single call
    - 10.2 Anatomy — Components of an agent
    """
    raw = text if text is not None else (
        OUTLINE_PATH.read_text(encoding="utf-8") if OUTLINE_PATH.exists() else ""
    )
    chapters: List[ChapterSpec] = []
    current: Optional[ChapterSpec] = None

    for line in raw.splitlines():
        line = line.rstrip()
        m_ch = re.match(r"^##\s+Chapter\s+(\d+)\s*[:\-–]?\s*(.+)$", line, re.I)
        if m_ch:
            if current:
                chapters.append(current)
            current = ChapterSpec(
                chapter_id=f"ch{m_ch.group(1)}",
                title=m_ch.group(2).strip(),
                status="planned",
                sections=[],
            )
            continue
        if current is None:
            continue
        m_status = re.match(r"^Status:\s*(\w+)", line, re.I)
        if m_status:
            current.status = m_status.group(1).lower()
            continue
        m_sec = re.match(r"^-\s+([\d.]+)\s+(.+?)(?:\s*[—\-–]\s*(.+))?$", line)
        if m_sec:
            current.sections.append(
                SectionSpec(
                    section_id=m_sec.group(1),
                    title=m_sec.group(2).strip(),
                    purpose=(m_sec.group(3) or "").strip(),
                )
            )
    if current:
        chapters.append(current)
    return chapters


def get_chapter_outline(chapter_id: str, text: Optional[str] = None) -> Optional[ChapterSpec]:
    cid = chapter_id if chapter_id.startswith("ch") else f"ch{chapter_id}"
    for ch in parse_outline(text):
        if ch.chapter_id == cid or ch.chapter_id == f"ch{chapter_id}":
            return ch
        # also match numeric
        if chapter_id.isdigit() and ch.chapter_id == f"ch{chapter_id}":
            return ch
    return None


def mark_chapter_status(chapter_id: str, status: str) -> str:
    """Update Status: line for a chapter in outline.md."""
    if not OUTLINE_PATH.exists():
        return "outline.md missing"
    text = OUTLINE_PATH.read_text(encoding="utf-8")
    lines = text.splitlines()
    cid_num = chapter_id.replace("ch", "")
    out: List[str] = []
    in_chapter = False
    status_set = False
    for line in lines:
        if re.match(rf"^##\s+Chapter\s+{cid_num}\b", line, re.I):
            in_chapter = True
            status_set = False
            out.append(line)
            continue
        if in_chapter and re.match(r"^##\s+Chapter\s+", line, re.I):
            if not status_set:
                out.append(f"Status: {status}")
                status_set = True
            in_chapter = False
        if in_chapter and re.match(r"^Status:", line, re.I):
            out.append(f"Status: {status}")
            status_set = True
            continue
        out.append(line)
    if in_chapter and not status_set:
        out.append(f"Status: {status}")
    OUTLINE_PATH.write_text("\n".join(out) + "\n", encoding="utf-8")
    return f"chapter {chapter_id} -> {status}"
