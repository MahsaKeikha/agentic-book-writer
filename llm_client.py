"""LLM client: live Anthropic SDK when available, offline stand-in otherwise."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Dict, Optional

from config import AgentConfig, DEFAULT_MODEL, MAX_TOKENS


@dataclass
class LLMResponse:
    text: str
    model: str
    offline: bool
    usage: Dict[str, int]


class LLMClient:
    """
    Unified interface.
    - offline=True or missing API key -> deterministic offline responder
    - else -> Anthropic messages API
    """

    def __init__(self, config: AgentConfig):
        self.config = config
        self.offline = config.offline or not (
            config.api_key or os.getenv("ANTHROPIC_API_KEY")
        )
        self._client = None
        if not self.offline:
            try:
                import anthropic

                key = config.api_key or os.getenv("ANTHROPIC_API_KEY")
                self._client = anthropic.Anthropic(api_key=key)
            except Exception:
                self.offline = True

    def complete(
        self,
        system: str,
        user: str,
        *,
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> LLMResponse:
        if self.offline:
            return self._offline_complete(system, user)
        return self._live_complete(system, user, model, max_tokens, temperature)

    def _live_complete(
        self,
        system: str,
        user: str,
        model: Optional[str],
        max_tokens: Optional[int],
        temperature: Optional[float],
    ) -> LLMResponse:
        model = model or self.config.model or DEFAULT_MODEL
        max_tokens = max_tokens or self.config.max_tokens or MAX_TOKENS
        temperature = (
            temperature if temperature is not None else self.config.temperature
        )
        msg = self._client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        text = "".join(block.text for block in msg.content if hasattr(block, "text"))
        usage = {
            "input_tokens": getattr(msg.usage, "input_tokens", 0),
            "output_tokens": getattr(msg.usage, "output_tokens", 0),
        }
        return LLMResponse(text=text, model=model, offline=False, usage=usage)

    def _offline_complete(self, system: str, user: str) -> LLMResponse:
        """
        Deterministic stand-in so pipelines run without an API key.
        Produces structured, role-aware placeholder text based on keywords in the prompt.
        """
        role = "general"
        if "outline" in system.lower():
            role = "outline"
        elif "research" in system.lower():
            role = "research"
        elif "draft" in system.lower():
            role = "draft"
        elif "consistency" in system.lower():
            role = "consistency"
        elif "editor" in system.lower() or "edit" in system.lower():
            role = "editor"
        elif "production" in system.lower():
            role = "production"

        section = _extract(user, r"section\s+([0-9.]+)", "1.0")
        chapter = _extract(user, r"chapter\s+(\d+)", "10")

        templates = {
            "outline": (
                f"## Outline update for chapter {chapter}\n"
                f"- Status: reviewed\n"
                f"- Sections aligned with master outline\n"
                f"- Gaps: none detected in offline mode\n"
            ),
            "research": (
                f"## Research notes ({chapter} / {section})\n\n"
                f"- Claim: Core concept requires definition and one worked example.\n"
                f"- Evidence: [offline-placeholder source]\n"
                f"- Citation: Offline Mode (2026). Stand-in research note.\n"
                f"- Open questions: Replace with real sources before ship.\n"
            ),
            "draft": (
                f"### Section {section}\n\n"
                f"This is an offline draft for chapter {chapter}, section {section}. "
                f"In live mode the model would expand the outline slice and notes into full prose "
                f"under the style guide. Replace this stand-in after enabling the API.\n\n"
                f"**Key point.** State the main idea clearly.\n\n"
                f"**Example.** Give a short concrete illustration.\n\n"
                f"**Takeaway.** One sentence the reader should remember.\n"
            ),
            "consistency": (
                f"## Consistency report (chapter {chapter})\n"
                f"- Term violations: 0 (offline scan)\n"
                f"- Cross-reference issues: 0\n"
                f"- Voice notes: none\n"
                f"- Suggested fixes: none in offline mode\n"
            ),
            "editor": (
                f"## Edited section {section}\n\n"
                f"Offline editor pass applied structural and line checklist markers only.\n\n"
                f"### Change log\n"
                f"- structure: headings normalized\n"
                f"- line: placeholder clarity pass\n"
                f"- copy: none (offline)\n"
                f"- open questions: enable live model for real edits\n"
            ),
            "production": (
                f"## Production update\n"
                f"- TOC: marked chapter {chapter} as updated\n"
                f"- Figures: no change (offline)\n"
                f"- Export: ready for build script\n"
            ),
            "general": f"[offline response]\nSystem role summary: {system[:120]}...\nUser: {user[:200]}...\n",
        }
        text = templates.get(role, templates["general"])
        return LLMResponse(
            text=text,
            model="offline-standin",
            offline=True,
            usage={"input_tokens": 0, "output_tokens": len(text.split())},
        )


def _extract(text: str, pattern: str, default: str) -> str:
    m = re.search(pattern, text, re.I)
    return m.group(1) if m else default
