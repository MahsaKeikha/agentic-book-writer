# Agentic Book Writer

Complete code for writing and editing a book with agentic AI.

## Structure

```
agentic_book_writer/
  config.py           # paths, model settings, style defaults
  memory.py           # short-term / long-term project memory
  tools/              # callable tools for agents
  agents/             # specialized agents (skills)
  checklists/         # edit and ship-gate checklists
  prompts/            # reusable system prompts
  orchestrator.py     # end-to-end chapter workflow
  examples/           # sample outline, style guide, chapter
  run_chapter.py      # CLI entry point
```

## Quick start

```bash
pip install anthropic  # optional; offline mode works without it
python run_chapter.py --chapter 10 --mode offline
```

Set `ANTHROPIC_API_KEY` for live model calls. Without it, agents use deterministic stand-ins so control flow is visible offline.
