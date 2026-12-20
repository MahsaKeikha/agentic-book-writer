"""Load and run markdown checklists."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional

from config import CHECKLISTS_DIR


@dataclass
class CheckItem:
    id: str
    text: str
    done: bool = False
    note: str = ""


def load_checklist(name: str) -> List[CheckItem]:
    """
    Load checklists/edit_pass.md or checklists/ship_gate.md
    Format:
    - [ ] Structure: Does every section match the outline?
    - [x] Already done item
    """
    path = CHECKLISTS_DIR / name
    if not path.exists():
        path = CHECKLISTS_DIR / f"{name}.md"
    if not path.exists():
        return []
    items: List[CheckItem] = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        m = re.match(r"^-\s+\[([ xX])\]\s+(.+)$", line)
        if m:
            items.append(
                CheckItem(
                    id=f"c{i}",
                    text=m.group(2).strip(),
                    done=m.group(1).lower() == "x",
                )
            )
    return items


def run_checklist(
    items: List[CheckItem],
    auto_notes: Optional[dict] = None,
) -> List[CheckItem]:
    """
    Mark items. In a live system, an LLM would evaluate each item.
    Here we accept optional auto_notes {item_id: note} and leave unchecked
    items for the human / editor agent to fill.
    """
    auto_notes = auto_notes or {}
    out = []
    for item in items:
        note = auto_notes.get(item.id, item.note)
        out.append(
            CheckItem(
                id=item.id, text=item.text, done=item.done or bool(note), note=note
            )
        )
    return out


def checklist_report(items: List[CheckItem]) -> str:
    lines = ["## Checklist report", ""]
    pending = 0
    for it in items:
        mark = "x" if it.done else " "
        lines.append(f"- [{mark}] {it.text}" + (f" — {it.note}" if it.note else ""))
        if not it.done:
            pending += 1
    lines.append("")
    lines.append(f"Pending: {pending} / {len(items)}")
    return "\n".join(lines)
