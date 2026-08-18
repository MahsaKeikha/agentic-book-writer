"""Skill: consistency — term drift, cross-refs, voice notes across chapters."""

from __future__ import annotations

from agents.base import BaseAgent, AgentResult
from tools.glossary_tools import load_glossary, check_terms
from tools.file_tools import list_chapters
from tools.outline_tools import get_chapter_outline


SYSTEM = """You are the Consistency agent for a technical book.
Compare the given chapter text against the glossary and style guide.
Report only: term violations, voice/register issues, broken cross-references, duplicate explanations.
Do not rewrite the chapter. Suggest fixes with locations.
"""


class ConsistencyAgent(BaseAgent):
    name = "consistency"

    def run(self, chapter_id: str, peer_chapter_ids: list[str] | None = None, **kwargs) -> AgentResult:
        result = AgentResult(ok=True, output="")
        prose = self.memory.read_chapter(chapter_id)
        if not prose:
            result.ok = False
            result.output = f"No draft found for {chapter_id}"
            return result

        glossary = load_glossary(self.memory.read_glossary())
        heuristic_issues = check_terms(prose, glossary)

        peers = peer_chapter_ids or []
        peer_text = []
        for pid in peers:
            t = self.memory.read_chapter(pid)
            if t:
                peer_text.append(f"### {pid}\n{t[:1500]}")

        user = (
            f"Chapter under review: {chapter_id}\n\n"
            f"## Glossary\n{self.memory.read_glossary()}\n\n"
            f"## Style guide (excerpt)\n{self.memory.read_style_guide()[:2000]}\n\n"
            f"## Chapter text\n{prose}\n\n"
            f"## Peer chapters (excerpts)\n" + ("\n".join(peer_text) if peer_text else "(none)") + "\n\n"
            f"Heuristic term issues already found: {heuristic_issues}\n"
            f"Produce a consistency report."
        )
        resp = self._complete(SYSTEM, user)
        report = resp.text
        if heuristic_issues:
            extra = "\n".join(f"- {k}: {v}" for k, v in heuristic_issues)
            report += f"\n\n### Heuristic flags\n{extra}\n"

        result.output = report
        result.artifacts["heuristic_issues"] = heuristic_issues
        result.artifacts["chapters_scanned"] = [chapter_id] + list(peers)
        result.add("consistency scan complete")
        return result
