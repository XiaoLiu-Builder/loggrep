"""Core filtering and summarization logic for loggrep.

Pure standard library, no side effects, easy to unit-test.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

LEVEL_RANK = {
    "DEBUG": 10,
    "INFO": 20,
    "WARN": 30,
    "WARNING": 30,
    "ERROR": 40,
    "FATAL": 50,
    "CRITICAL": 50,
}

# Canonical name for aliases.
LEVEL_CANON = {
    "DEBUG": "DEBUG",
    "INFO": "INFO",
    "WARN": "WARN",
    "WARNING": "WARN",
    "ERROR": "ERROR",
    "FATAL": "FATAL",
    "CRITICAL": "FATAL",
}

_LEVEL_RE = re.compile(
    r"\b(DEBUG|INFO|WARN(?:ING)?|ERROR|FATAL|CRITICAL)\b", re.IGNORECASE
)
_TS_RE = re.compile(
    r"(\d{4}[-/]\d{2}[-/]\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?)"
)
_TS_FORMATS = (
    "%Y-%m-%d %H:%M:%S.%f",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%dT%H:%M:%S.%f",
    "%Y-%m-%dT%H:%M:%S",
    "%Y/%m/%d %H:%M:%S",
)


def detect_level(line: str) -> Optional[str]:
    """Return the canonical severity level found in a line, or None."""
    m = _LEVEL_RE.search(line)
    if not m:
        return None
    return LEVEL_CANON.get(m.group(1).upper())


def level_rank(name: Optional[str]) -> int:
    if not name:
        return 0
    return LEVEL_RANK.get(name, 0)


def parse_timestamp(line: str) -> Optional[datetime]:
    """Extract a timestamp from a line; return None when absent/unparseable."""
    m = _TS_RE.search(line)
    if not m:
        return None
    raw = m.group(1).replace("/", "-")
    for fmt in _TS_FORMATS:
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    return None


@dataclass
class Entry:
    lineno: int
    line: str
    level: Optional[str] = None
    timestamp: Optional[datetime] = None


@dataclass
class Result:
    entries: list[Entry] = field(default_factory=list)
    level_counts: dict[str, int] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.entries)

    def to_dict(self) -> dict:
        return {
            "total": self.total,
            "level_counts": self.level_counts,
            "entries": [
                {
                    "lineno": e.lineno,
                    "level": e.level,
                    "timestamp": e.timestamp.isoformat() if e.timestamp else None,
                    "line": e.line,
                }
                for e in self.entries
            ],
            "errors": self.errors,
        }


def _keyword_hit(line: str, keywords: list[str], case_sensitive: bool) -> bool:
    if not keywords:
        return True
    hay = line if case_sensitive else line.lower()
    for kw in keywords:
        needle = kw if case_sensitive else kw.lower()
        if needle in hay:
            return True
    return False


def passes(
    line: str,
    min_rank: int = 0,
    keywords: Optional[list[str]] = None,
    case_sensitive: bool = False,
    since: Optional[datetime] = None,
    until: Optional[datetime] = None,
) -> bool:
    """Decide whether a single line matches the active filters."""
    keywords = keywords or []
    lvl = detect_level(line)
    if min_rank and level_rank(lvl) < min_rank:
        return False
    if not _keyword_hit(line, keywords, case_sensitive):
        return False
    if since or until:
        ts = parse_timestamp(line)
        if ts is None:
            return False
        if since and ts < since:
            return False
        if until and ts > until:
            return False
    return True


def scan_lines(
    lines: list[str],
    min_rank: int = 0,
    keywords: Optional[list[str]] = None,
    case_sensitive: bool = False,
    since: Optional[datetime] = None,
    until: Optional[datetime] = None,
) -> Result:
    """Filter an iterable of lines and build a summarized result."""
    result = Result()
    counts: dict[str, int] = {}
    for i, raw in enumerate(lines, start=1):
        line = raw.rstrip("\n")
        if not passes(line, min_rank, keywords, case_sensitive, since, until):
            continue
        lvl = detect_level(line)
        entry = Entry(
            lineno=i,
            line=line,
            level=lvl,
            timestamp=parse_timestamp(line),
        )
        result.entries.append(entry)
        if lvl:
            counts[lvl] = counts.get(lvl, 0) + 1
    result.level_counts = dict(sorted(counts.items(), key=lambda kv: level_rank(kv[0])))
    return result
