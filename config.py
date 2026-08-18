"""Project configuration for the agentic book writer."""

from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

# Root of the book project (source of truth files live here)
BOOK_ROOT = Path(__file__).resolve().parent / "examples" / "sample_book"

CHAPTERS_DIR = BOOK_ROOT / "chapters"
NOTES_DIR = BOOK_ROOT / "notes"
CHECKLISTS_DIR = Path(__file__).resolve().parent / "checklists"
PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"

OUTLINE_PATH = BOOK_ROOT / "outline.md"
STYLE_GUIDE_PATH = BOOK_ROOT / "style_guide.md"
GLOSSARY_PATH = BOOK_ROOT / "glossary.md"
RESEARCH_LOG_PATH = NOTES_DIR / "research_log.md"

# Model settings (used only when ANTHROPIC_API_KEY is set)
DEFAULT_MODEL = "claude-sonnet-4-20250514"
MAX_TOKENS = 4096
TEMPERATURE = 0.3

# Agent limits
MAX_AGENT_STEPS = 12
MAX_SECTION_WORDS = 1200


@dataclass
class AgentConfig:
    """Runtime config passed into every agent."""
    book_root: Path = field(default_factory=lambda: BOOK_ROOT)
    model: str = DEFAULT_MODEL
    max_tokens: int = MAX_TOKENS
    temperature: float = TEMPERATURE
    offline: bool = True  # True = no API calls; deterministic stand-ins
    api_key: Optional[str] = None

    def ensure_dirs(self) -> None:
        CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)
        NOTES_DIR.mkdir(parents=True, exist_ok=True)
        (NOTES_DIR / "sources").mkdir(parents=True, exist_ok=True)
