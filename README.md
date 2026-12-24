<div align="center">

# loggrep

**Triage noisy logs offline by severity, keyword and time window — one command, zero dependencies.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Cross%20Platform-lightgrey.svg)](#)
[![Status](https://img.shields.io/badge/status-MVP-orange.svg)](#roadmap)

[English](./README.md) · [简体中文](./README.zh-CN.md)

</div>

## Why

Production logs are usually too verbose to read by hand and too varied to feed into a
heavyweight SaaS tool. You need a quick local check that keeps the lines that matter
— errors, a keyword, a time window — and drops the rest, without uploading your logs
anywhere.

**loggrep** reads plain log files (or stdin), detects the severity level of each line
(`DEBUG / INFO / WARN / ERROR / FATAL`, with common aliases like `WARNING`, `FATAL`),
filters by level, keyword and ISO time window, prints a level-count summary, and can
emit JSON or write a report file. Pure standard library, offline and private.

## What you get

```text
$ loggrep app.log --min-level ERROR --match timeout

Total matches: 3
  ERROR: 2
  FATAL: 1

    42  ERROR  request timed out after 30s
   118  ERROR  upstream timeout on /api/checkout
   209  FATAL  connection dropped after retry
```

- **Level-aware filtering** — recognize `INFO/WARN/ERROR/FATAL` and aliases such as
  `WARNING`, `CRITICAL`; keep entries at or above a chosen level.
- **Keyword OR match** — repeat `--match` to keep any line containing one of the
  keywords; case-sensitive mode available.
- **Time window** — slice logs with `--since` / `--until` (ISO 8601 timestamps); lines
  without a timestamp are excluded when a window is set.
- **Level summary** — a count breakdown printed before the matching entries.
- **Offline & private** — everything runs locally; log content never leaves the disk.
- **Zero hard dependencies** — Python standard library only.
- **JSON / report file** — `--json` for other tools, `--out` to write a report.
- **CI-friendly exit code** — `--fail-on-error` exits `1` when any `ERROR/FATAL` line
  matches, so it can gate a pipeline.

## Quick start

> Requires Python 3.11+.

### Install from source

```bash
git clone https://github.com/XiaoLiu-Builder/loggrep.git
cd loggrep
pip install -e .
```

### Run without installing

```bash
set PYTHONPATH=src
python -m loggrep app.log --min-level ERROR
```

## Commands

| Command | What it does |
|---|---|
| `loggrep [files]` | Read one or more log files (or stdin) and print a summary + matching lines. |
| `loggrep [files] --min-level ERROR` | Keep entries at or above this level. |
| `loggrep [files] --match timeout --match crash` | Keep lines containing any keyword (OR). |
| `loggrep [files] --case-sensitive` | Case-sensitive keyword match. |
| `loggrep [files] --since 2026-12-23T10:00:00 --until 2026-12-23T11:00:00` | Time-window filter. |
| `loggrep [files] --top 50` | Raise the printed entry limit in text mode. |
| `loggrep [files] --json` | Emit a JSON report. |
| `loggrep [files] --out report.txt` | Write the report to a file. |
| `loggrep [files] --fail-on-error` | Exit `1` when an `ERROR/FATAL` line matches. |

## Level detection

| Canonical | Accepted aliases |
|---|---|
| `DEBUG` | `debug` |
| `INFO` | `info`, `notice` |
| `WARN` | `warning` |
| `ERROR` | `error` |
| `FATAL` | `critical`, `fatal` |

## Roadmap

- [ ] Regex keyword matching and negative (exclude) filters
- [ ] Multi-file merge by timestamp
- [ ] Colored terminal output and log format detection (JSON logs, stack traces)
- [ ] Trend summary: errors per minute / per hour
- [ ] Tail-follow mode

## Contributing

Issues and PRs are welcome. Keep the standard-library-first principle: a new hard
dependency needs a good reason.

## License

[MIT](./LICENSE)
