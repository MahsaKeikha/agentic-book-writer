"""Tools callable by book-writing agents."""

from .file_tools import read_file, write_file, list_chapters, append_file
from .outline_tools import parse_outline, get_chapter_outline, mark_chapter_status
from .glossary_tools import load_glossary, check_terms
from .checklist_tools import load_checklist, run_checklist
from .diff_tools import simple_diff_summary
from .wordcount_tools import word_count, trim_to_limit

__all__ = [
    "read_file",
    "write_file",
    "list_chapters",
    "append_file",
    "parse_outline",
    "get_chapter_outline",
    "mark_chapter_status",
    "load_glossary",
    "check_terms",
    "load_checklist",
    "run_checklist",
    "simple_diff_summary",
    "word_count",
    "trim_to_limit",
]
