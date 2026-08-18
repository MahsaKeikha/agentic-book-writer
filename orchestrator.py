"""
End-to-end chapter workflow:
  brief (outline) -> research -> draft sections -> consistency -> edit -> ship gate
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from config import AgentConfig
from memory import ProjectMemory
from llm_client import LLMClient
from agents.outline_agent import OutlineAgent
from agents.research_agent import ResearchAgent
from agents.draft_agent import DraftAgent
from agents.consistency_agent import ConsistencyAgent
from agents.editor_agent import EditorAgent
from agents.production_agent import ProductionAgent
from tools.outline_tools import get_chapter_outline


@dataclass
class ChapterRunReport:
    chapter_id: str
    steps: List[str] = field(default_factory=list)
    ok: bool = True
    final_path: Optional[str] = None

    def log(self, msg: str) -> None:
        self.steps.append(msg)
        print(f"[orchestrator] {msg}")


class ChapterOrchestrator:
    def __init__(self, config: Optional[AgentConfig] = None):
        self.config = config or AgentConfig()
        self.config.ensure_dirs()
        self.memory = ProjectMemory()
        self.llm = LLMClient(self.config)
        self.outline = OutlineAgent(self.config, self.memory, self.llm)
        self.research = ResearchAgent(self.config, self.memory, self.llm)
        self.draft = DraftAgent(self.config, self.memory, self.llm)
        self.consistency = ConsistencyAgent(self.config, self.memory, self.llm)
        self.editor = EditorAgent(self.config, self.memory, self.llm)
        self.production = ProductionAgent(self.config, self.memory, self.llm)

    def run_chapter(
        self,
        chapter_id: str,
        *,
        skip_research: bool = False,
        skip_edit: bool = False,
        auto_ship: bool = False,
        peer_ids: Optional[List[str]] = None,
    ) -> ChapterRunReport:
        report = ChapterRunReport(chapter_id=chapter_id)
        cid = chapter_id if chapter_id.startswith("ch") else f"ch{chapter_id}"

        # Step 1: outline / brief
        o = self.outline.run(chapter_id=cid)
        report.log("Step 1 outline review: " + ("ok" if o.ok else "FAIL"))
        if not o.ok:
            report.ok = False
            return report
        self.outline.set_status(cid, "drafting")

        ch = get_chapter_outline(cid)
        if not ch or not ch.sections:
            report.log("No sections in outline; aborting")
            report.ok = False
            return report

        # Step 2–3: research + draft each section
        prev_summary = ""
        for sec in ch.sections:
            if not skip_research:
                r = self.research.run(cid, sec.section_id, query=sec.purpose or sec.title)
                report.log(f"Step 2 research {sec.section_id}: {'ok' if r.ok else 'FAIL'}")
            d = self.draft.run(cid, sec.section_id, previous_summary=prev_summary)
            report.log(
                f"Step 3 draft {sec.section_id}: {'ok' if d.ok else 'FAIL'} "
                f"({d.artifacts.get('word_count', '?')} words)"
            )
            if not d.ok:
                report.ok = False
                return report
            prev_summary = d.output.strip().splitlines()[-1] if d.output.strip() else ""
            report.final_path = d.artifacts.get("path")

        # Step 4: consistency
        c = self.consistency.run(cid, peer_chapter_ids=peer_ids or [])
        report.log("Step 4 consistency: " + ("ok" if c.ok else "FAIL"))

        # Step 5: edit
        if not skip_edit:
            e = self.editor.run(cid)
            report.log("Step 5 editor: " + ("ok" if e.ok else "FAIL"))
            report.final_path = e.artifacts.get("path", report.final_path)

        # Step 6: production / optional ship
        p = self.production.run(cid, mark_done=auto_ship)
        report.log("Step 6 production: " + ("ok" if p.ok else "FAIL") + (" [SHIPPED]" if auto_ship else " [awaiting human gate]"))
        if not auto_ship:
            report.log("HUMAN SHIP GATE: review chapter, then call production with mark_done=True")

        return report
