#!/usr/bin/env python3
"""CLI: run the agentic chapter workflow."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

# Allow running from package directory
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import AgentConfig
from orchestrator import ChapterOrchestrator


def main() -> int:
    parser = argparse.ArgumentParser(description="Agentic book writer — run one chapter")
    parser.add_argument("--chapter", required=True, help="Chapter id, e.g. 10 or ch10")
    parser.add_argument("--offline", action="store_true", default=True, help="Use offline stand-ins (default)")
    parser.add_argument("--live", action="store_true", help="Call Anthropic API (needs ANTHROPIC_API_KEY)")
    parser.add_argument("--skip-research", action="store_true")
    parser.add_argument("--skip-edit", action="store_true")
    parser.add_argument("--ship", action="store_true", help="Mark chapter done after production step")
    parser.add_argument("--peers", default="", help="Comma-separated peer chapter ids for consistency scan")
    args = parser.parse_args()

    offline = not args.live
    config = AgentConfig(
        offline=offline,
        api_key=os.getenv("ANTHROPIC_API_KEY"),
    )
    orch = ChapterOrchestrator(config)
    peers = [p.strip() for p in args.peers.split(",") if p.strip()]

    print(f"Running chapter {args.chapter} (offline={config.offline})")
    report = orch.run_chapter(
        args.chapter,
        skip_research=args.skip_research,
        skip_edit=args.skip_edit,
        auto_ship=args.ship,
        peer_ids=peers,
    )
    print("\n=== REPORT ===")
    for step in report.steps:
        print(" -", step)
    print("ok:", report.ok)
    print("path:", report.final_path)
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
