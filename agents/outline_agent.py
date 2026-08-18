"""Skill: planning and structure — maintain outline, detect gaps."""

from __future__ import annotations

from agents.base import BaseAgent, AgentResult
from tools.outline_tools import parse_outline, get_chapter_outline, mark_chapter_status
from tools.file_tools import read_file


SYSTEM = """You are the Outline agent for a technical book.
Your job: maintain the master outline, map drafts to sections, and report gaps.
Do not write chapter prose. Output concise markdown reports only.
"""


class OutlineAgent(BaseAgent):
    name = "outline"

    def run(self, chapter_id: str = "", **kwargs) -> AgentResult:
        result = AgentResult(ok=True, output="")
        outline_text = self.memory.read_outline()
        chapters = parse_outline(outline_text)
        result.add(f"parsed {len(chapters)} chapters from outline")

        if chapter_id:
            ch = get_chapter_outline(chapter_id, outline_text)
            if not ch:
                result.ok = False
                result.output = f"Chapter {chapter_id} not found in outline."
                return result
            user = (
                f"Review chapter {chapter_id} ({ch.title}).\n"
                f"Status: {ch.status}\n"
                f"Sections:\n"
                + "\n".join(f"- {s.section_id} {s.title} — {s.purpose}" for s in ch.sections)
                + "\n\nReport gaps, ordering issues, and whether status should change."
            )
            resp = self._complete(SYSTEM, user)
            result.output = resp.text
            result.artifacts["chapter"] = ch
            result.artifacts["sections"] = [s.section_id for s in ch.sections]
            result.add("outline review complete")
            return result

        # Full outline health check
        user = f"Full outline:\n{outline_text}\n\nSummarize status of all chapters and list any missing section purposes."
        resp = self._complete(SYSTEM, user)
        result.output = resp.text
        result.artifacts["chapter_count"] = len(chapters)
        return result

    def set_status(self, chapter_id: str, status: str) -> str:
        return mark_chapter_status(chapter_id, status)
