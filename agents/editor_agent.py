"""Skill: editing — structure, line, copy passes with checklist."""

from __future__ import annotations

from agents.base import BaseAgent, AgentResult
from tools.checklist_tools import load_checklist, run_checklist, checklist_report
from tools.diff_tools import simple_diff_summary
from tools.file_tools import write_file
from config import CHECKLISTS_DIR


SYSTEM = """You are the Editor agent for a technical book.
Run the edit checklist in order: structure, then line, then copy.
Do not change meaning or add new facts.
Output:
1) revised markdown for the chapter (or section)
2) bullet change log by category
3) open questions for the human
"""


class EditorAgent(BaseAgent):
    name = "editor"

    def run(self, chapter_id: str, checklist_name: str = "edit_pass.md", **kwargs) -> AgentResult:
        result = AgentResult(ok=True, output="")
        before = self.memory.read_chapter(chapter_id)
        if not before:
            result.ok = False
            result.output = f"No draft for {chapter_id}"
            return result

        items = load_checklist(checklist_name)
        result.add(f"loaded checklist {checklist_name} ({len(items)} items)")

        style = self.memory.read_style_guide()
        user = (
            f"Edit chapter {chapter_id}.\n\n"
            f"## Checklist items\n"
            + "\n".join(f"- {it.text}" for it in items)
            + f"\n\n## Style guide\n{style}\n\n"
            f"## Current draft\n{before}\n"
        )
        resp = self._complete(SYSTEM, user)
        after = resp.text

        # Persist edited chapter (full response may include change log; store all for offline transparency)
        path = self.memory.write_chapter(chapter_id, after)
        diff = simple_diff_summary(before, after)

        # Mark checklist with placeholder notes in offline mode
        notes = {it.id: "reviewed in editor pass" for it in items}
        checked = run_checklist(items, auto_notes=notes)
        report = checklist_report(checked)

        result.output = after
        result.artifacts["path"] = str(path)
        result.artifacts["diff"] = diff
        result.artifacts["checklist_report"] = report
        result.add("editor pass complete")
        return result
