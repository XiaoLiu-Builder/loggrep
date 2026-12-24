"""Command-line interface for loggrep."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from . import __version__
from .core import LEVEL_RANK, detect_level, level_rank, scan_lines


def _parse_dt(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    return datetime.fromisoformat(value)


def _read_lines(paths: list[str]) -> tuple[list[str], list[str]]:
    lines: list[str] = []
    errors: list[str] = []
    if not paths:
        return sys.stdin.readlines(), errors
    for p in paths:
        path = Path(p)
        try:
            lines.extend(path.read_text(encoding="utf-8", errors="replace").splitlines())
        except OSError as exc:
            errors.append(f"{p}: {exc}")
    return lines, errors


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="loggrep",
        description="Filter and triage logs offline by severity, keyword and time window.",
    )
    parser.add_argument("paths", nargs="*", help="Log files (default: stdin).")
    parser.add_argument("--min-level", choices=["DEBUG", "INFO", "WARN", "ERROR", "FATAL"],
                        help="Keep entries at or above this level.")
    parser.add_argument("--match", action="append", default=[],
                        help="Keyword the line must contain (repeatable, OR logic).")
    parser.add_argument("--case-sensitive", action="store_true", help="Case-sensitive keyword match.")
    parser.add_argument("--since", help="Only entries after this ISO timestamp, e.g. 2026-12-23T10:00:00.")
    parser.add_argument("--until", help="Only entries before this ISO timestamp.")
    parser.add_argument("--top", type=int, default=20, help="Max entries to print in text mode.")
    parser.add_argument("--json", action="store_true", help="Emit JSON report.")
    parser.add_argument("--out", help="Write report to a file instead of stdout.")
    parser.add_argument("--fail-on-error", action="store_true",
                        "Exit 1 when any ERROR/FATAL entry matches.")
    parser.add_argument("--version", action="version", version=f"loggrep {__version__}")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        since = _parse_dt(args.since)
        until = _parse_dt(args.until)
    except ValueError as exc:
        print(f"Invalid timestamp: {exc}", file=sys.stderr)
        return 2

    lines, read_errors = _read_lines(args.paths)
    min_rank = level_rank(args.min_level) if args.min_level else 0

    result = scan_lines(
        lines,
        min_rank=min_rank,
        keywords=args.match,
        case_sensitive=args.case_sensitive,
        since=since,
        until=until,
    )
    result.errors.extend(read_errors)

    payload = result.to_dict()

    if args.json:
        text = json.dumps(payload, ensure_ascii=False, indent=2)
    else:
        text = _render_text(result, args.top)

    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)

    if args.fail_on_error:
        worst = max((level_rank(e.level) for e in result.entries), default=0)
        if worst >= LEVEL_RANK["ERROR"]:
            return 1
    return 0


def _render_text(result, top: int) -> str:
    out: list[str] = []
    out.append(f"Total matches: {result.total}")
    if result.level_counts:
        for lvl, count in result.level_counts.items():
            out.append(f"  {lvl:<5}: {count}")
    if result.errors:
        out.append("Read errors:")
        for err in result.errors:
            out.append(f"  - {err}")
    out.append("")
    shown = result.entries[:top]
    for e in shown:
        lvl = e.level or "?"
        out.append(f"{e.lineno:>6}  {lvl:<5}  {e.line}")
    if result.total > top:
        out.append(f"\n... {result.total - top} more (use --top to raise the limit)")
    return "\n".join(out)
