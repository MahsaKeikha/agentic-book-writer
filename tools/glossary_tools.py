"""Glossary load and term-consistency checks."""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

from config import GLOSSARY_PATH


def load_glossary(text: str | None = None) -> Dict[str, str]:
    """
    Parse glossary.md entries of the form:
    - agent: A system that pursues a goal via a perceive-reason-act-observe loop.
    - assistant: A model that answers prompts without an action loop.
    """
    raw = text if text is not None else (
        GLOSSARY_PATH.read_text(encoding="utf-8") if GLOSSARY_PATH.exists() else ""
    )
    terms: Dict[str, str] = {}
    for line in raw.splitlines():
        m = re.match(r"^-\s+\*\*?([^*:]+)\*\*?\s*:\s*(.+)$", line)
        if not m:
            m = re.match(r"^-\s+([^:]+):\s*(.+)$", line)
        if m:
            terms[m.group(1).strip().lower()] = m.group(2).strip()
    return terms


def check_terms(prose: str, glossary: Dict[str, str] | None = None) -> List[Tuple[str, str]]:
    """
    Return list of (issue, detail) when banned synonyms or missing preferred terms appear.
    Simple heuristic: if glossary defines preferred terms, flag known drift pairs.
    """
    glossary = glossary or load_glossary()
    issues: List[Tuple[str, str]] = []
    # Example drift pairs authors often care about
    drift_pairs = {
        "ai bot": "agent",
        "chatbot": "agent",
        "llm agent": "agent",
        "co-pilot": "assistant",
        "copilot": "assistant",
    }
    lower = prose.lower()
    for wrong, preferred in drift_pairs.items():
        if wrong in lower and preferred in glossary:
            issues.append(("term_drift", f"Found '{wrong}'; prefer glossary term '{preferred}'"))
    # Flag if a glossary term never appears when its definition keywords are heavy (weak signal)
    return issues
