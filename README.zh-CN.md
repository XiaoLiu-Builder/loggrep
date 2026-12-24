<div align="center">

# loggrep

**离线按级别、关键词和时间窗口筛选嘈杂日志，一条命令，零依赖。**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Cross%20Platform-lightgrey.svg)](#)
[![Status](https://img.shields.io/badge/status-MVP-orange.svg)](#roadmap)

[English](./README.md) · [简体中文](./README.zh-CN.md)

</div>

## 为什么需要

线上日志往往多到没法手工逐行看，又杂到不方便直接丢进重型 SaaS 工具。你需要一个本地快速检查：只留下重要的行——错误、关键词、某个时间窗口内的记录——其余全部过滤掉，而且日志内容不会上传到任何地方。

**loggrep** 读取普通日志文件（或标准输入），识别每行的严重级别（`DEBUG / INFO / WARN / ERROR / FATAL`，兼容 `WARNING`、`FATAL` 等常见别名），按级别、关键词和 ISO 时间窗口过滤，打印级别统计摘要，可输出 JSON 或写入报告文件。纯标准库，离线、私有。

## 功能一览

```text
$ loggrep app.log --min-level ERROR --match timeout

Total matches: 3
  ERROR: 2
  FATAL: 1

    42  ERROR  request timed out after 30s
   118  ERROR  upstream timeout on /api/checkout
   209  FATAL  connection dropped after retry
```

- **级别感知过滤** — 识别 `INFO/WARN/ERROR/FATAL` 及 `WARNING`、`CRITICAL` 等别名；只保留不低于指定级别的条目。
- **关键词 OR 匹配** — 可重复 `--match`，保留包含任一关键词的行；支持区分大小写。
- **时间窗口** — 用 `--since` / `--until`（ISO 8601 时间戳）切片；设置窗口后，无时间戳的行会被排除。
- **级别摘要** — 先打印各级别计数，再输出匹配条目。
- **离线私有** — 全部本地运行，日志内容不落盘外传。
- **零硬依赖** — 仅使用 Python 标准库。
- **JSON / 报告文件** — `--json` 供其他工具消费，`--out` 写入报告文件。
- **友好的退出码** — `--fail-on-error` 在出现 `ERROR/FATAL` 匹配时退出码为 `1`，可接入流水线。

## 快速开始

> 需要 Python 3.11+。

### 从源码安装

```bash
git clone https://github.com/XiaoLiu-Builder/loggrep.git
cd loggrep
pip install -e .
```

### 免安装运行

```bash
set PYTHONPATH=src
python -m loggrep app.log --min-level ERROR
```

## 命令说明

| 命令 | 作用 |
|---|---|
| `loggrep [files]` | 读取一个或多个日志文件（或标准输入），打印摘要与匹配行。 |
| `loggrep [files] --min-level ERROR` | 保留不低于该级别的条目。 |
| `loggrep [files] --match timeout --match crash` | 保留包含任一关键词的行（OR）。 |
| `loggrep [files] --case-sensitive` | 关键词区分大小写。 |
| `loggrep [files] --since 2026-12-23T10:00:00 --until 2026-12-23T11:00:00` | 按时间窗口过滤。 |
| `loggrep [files] --top 50` | 提高文本模式下打印的条目上限。 |
| `loggrep [files] --json` | 输出 JSON 报告。 |
| `loggrep [files] --out report.txt` | 将报告写入文件。 |
| `loggrep [files] --fail-on-error` | 出现 `ERROR/FATAL` 匹配时退出码为 `1`。 |

## 级别识别

| 标准级别 | 兼容别名 |
|---|---|
| `DEBUG` | `debug` |
| `INFO` | `info`、`notice` |
| `WARN` | `warning` |
| `ERROR` | `error` |
| `FATAL` | `critical`、`fatal` |

## 路线图

- [ ] 正则关键词匹配与排除（反向过滤）
- [ ] 多文件按时间戳合并
- [ ] 彩色终端输出，识别 JSON 日志与堆栈格式
- [ ] 趋势汇总：每分钟 / 每小时错误数
- [ ] 实时跟踪（tail）模式

## 参与贡献

欢迎提交 Issue 和 PR。请优先保持标准库优先原则：引入新的硬依赖需要充分理由。

## 许可证

[MIT](./LICENSE)
