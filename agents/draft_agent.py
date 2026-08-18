"""Skill: drafting — one section at a time from outline + notes + style."""

from __future__ import annotations

from agents.base import BaseAgent, AgentResult
from tools.outline_tools import get_chapter_outline
from tools.wordcount_tools import word_count, trim_to_limit
from config import MAX_SECTION_WORDS


SYSTEM = """You are the Draft agent for a technical book.
Write ONLY the requested section.
Rules:
- Follow the outline purpose and style guide.
- Use glossary terms exactly.
- Do not invent facts not present in notes; mark [NEEDS SOURCE] if needed.
- Do not rewrite other sections.
- End with a one-line summary of what you wrote.
"""


class DraftAgent(BaseAgent):
    name = "draft"

    def run(
        self,
        chapter_id: str,
        section_id: str,
        previous_summary: str = "",
        max_words: int = MAX_SECTION_WORDS,
        **kwargs,
    ) -> AgentResult:
        result = AgentResult(ok=True, output="")
        ch = get_chapter_outline(chapter_id)
        if not ch:
            result.ok = False
            result.output = f"No outline entry for {chapter_id}"
            return result

        section = next((s for s in ch.sections if s.section_id == section_id), None)
        title = section.title if section else section_id
        purpose = section.purpose if section else ""

        style = self.memory.read_style_guide()
        glossary = self.memory.read_glossary()
        notes = self.memory.read_section_notes(chapter_id, section_id)

        user = (
            f"Write section {section_id} of chapter {chapter_id}.\n"
            f"Title: {title}\nPurpose: {purpose}\n"
            f"Target max words: {max_words}\n\n"
            f"## Style guide\n{style}\n\n"
            f"## Glossary\n{glossary}\n\n"
            f"## Notes\n{notes or '(no notes — stay high-level and mark gaps)'}\n\n"
            f"## Previous section summary\n{previous_summary or '(start of chapter)'}\n"
        )
        resp = self._complete(SYSTEM, user)
        prose = resp.text
        wc = word_count(prose)
        if wc > max_words:
            prose = trim_to_limit(prose, max_words)
            result.add(f"trimmed from {wc} to ~{max_words} words")

        # Append section into chapter file (accumulate)
        existing = self.memory.read_chapter(chapter_id)
        if existing and section_id in existing:
            # replace existing section block if marked
            updated = existing  # simple offline: append marker
            updated += f"\n\n<!-- redraft {section_id} -->\n\n{prose}\n"
        else:
            header = f"# Chapter {chapter_id.replace('ch', '')}: {ch.title}\n\n" if not existing else ""
            updated = (existing or header) + f"\n\n{prose}\n"
        path = self.memory.write_chapter(chapter_id, updated)

        self.memory.push_working(f"drafted {chapter_id}/{section_id} ({word_count(prose)} words)")
        self.memory.remember(
            __import__("memory", fromlist=["MemoryItem"]).MemoryItem(
                key=f"summary:{chapter_id}:{section_id}",
                content=prose.strip().splitlines()[-1] if prose.strip() else "",
                kind="section_summary",
                chapter_id=chapter_id,
            )
        )

        result.output = prose
        result.artifacts["path"] = str(path)
        result.artifacts["word_count"] = word_count(prose)
        result.add(f"section drafted -> {path}")
        return result
