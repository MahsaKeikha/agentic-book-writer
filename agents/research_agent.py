"""Skill: research and grounding — notes with citations only."""

from __future__ import annotations

from datetime import datetime, timezone

from agents.base import BaseAgent, AgentResult
from tools.outline_tools import get_chapter_outline


SYSTEM = """You are the Research agent for a technical book.
Gather or structure notes for ONE section only.
Rules:
- Every claim needs a citation line.
- Never invent sources. If offline or unknown, mark [NEEDS SOURCE].
- Output markdown notes: Claim / Evidence / Citation / Open questions.
"""


class ResearchAgent(BaseAgent):
    name = "research"

    def run(self, chapter_id: str, section_id: str, query: str = "", **kwargs) -> AgentResult:
        result = AgentResult(ok=True, output="")
        ch = get_chapter_outline(chapter_id)
        section_title = section_id
        purpose = ""
        if ch:
            for s in ch.sections:
                if s.section_id == section_id:
                    section_title = s.title
                    purpose = s.purpose
                    break

        existing = self.memory.read_section_notes(chapter_id, section_id)
        user = (
            f"Chapter {chapter_id}, section {section_id}: {section_title}\n"
            f"Purpose: {purpose}\n"
            f"Research query: {query or purpose or section_title}\n"
            f"Existing notes:\n{existing or '(none)'}\n\n"
            f"Produce structured research notes for this section only."
        )
        resp = self._complete(SYSTEM, user)
        notes = resp.text
        path = self.memory.write_section_notes(chapter_id, section_id, notes)
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        self.memory.append_research_log(
            f"[{stamp}] {chapter_id}/{section_id} — notes written -> {path}"
        )
        result.output = notes
        result.artifacts["path"] = str(path)
        result.add(f"notes saved to {path}")
        return result
