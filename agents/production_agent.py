"""Skill: production — TOC/status updates and export readiness."""

from __future__ import annotations

from datetime import datetime, timezone

from agents.base import BaseAgent, AgentResult
from tools.outline_tools import mark_chapter_status, parse_outline
from tools.file_tools import list_chapters, write_file
from config import BOOK_ROOT


SYSTEM = """You are the Production agent for a technical book.
Update front-matter lists and report export readiness.
Do not invent design. Output a short production report in markdown.
"""


class ProductionAgent(BaseAgent):
    name = "production"

    def run(self, chapter_id: str, mark_done: bool = False, **kwargs) -> AgentResult:
        result = AgentResult(ok=True, output="")
        if mark_done:
            msg = mark_chapter_status(chapter_id, "done")
            result.add(msg)

        chapters = list_chapters()
        outline = parse_outline()
        status_lines = []
        for ch in outline:
            status_lines.append(f"- {ch.chapter_id}: {ch.status} ({ch.title})")

        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        toc_stub = (
            "# Generated TOC stub\n\n"
            + "\n".join(status_lines)
            + f"\n\n_Updated {stamp}_\n"
        )
        toc_path = BOOK_ROOT / "exports" / "TOC_STUB.md"
        write_file(toc_path, toc_stub)

        user = (
            f"Chapter touched: {chapter_id}\n"
            f"Chapter files on disk: {chapters}\n"
            f"Outline statuses:\n" + "\n".join(status_lines) + "\n"
            f"Mark done: {mark_done}\n"
            f"Produce a production report."
        )
        resp = self._complete(SYSTEM, user)
        result.output = resp.text
        result.artifacts["toc_path"] = str(toc_path)
        result.artifacts["chapters_on_disk"] = chapters
        result.add("production update complete")
        return result
