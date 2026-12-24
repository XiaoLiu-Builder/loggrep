import unittest
from datetime import datetime

from loggrep.core import detect_level, level_rank, parse_timestamp, scan_lines

SAMPLE = [
    "2026-12-23 10:00:01 INFO  app started",
    "2026-12-23 10:00:02 DEBUG connecting db",
    "2026-12-23 10:00:03 WARN  slow query on orders",
    "2026-12-23 10:00:04 ERROR connection refused",
    "2026-12-23 10:00:05 FATAL process crashed",
]


class TestLevels(unittest.TestCase):
    def test_detect_level_aliases(self):
        self.assertEqual(detect_level("WARNING: disk almost full"), "WARN")
        self.assertEqual(detect_level("CRITICAL failure"), "FATAL")
        self.assertEqual(detect_level("INFO ok"), "INFO")
        self.assertIsNone(detect_level("plain text no level"))

    def test_rank_order(self):
        self.assertLess(level_rank("INFO"), level_rank("WARN"))
        self.assertLess(level_rank("WARN"), level_rank("ERROR"))
        self.assertLess(level_rank("ERROR"), level_rank("FATAL"))

    def test_parse_timestamp(self):
        ts = parse_timestamp("2026-12-23 10:00:04 ERROR x")
        self.assertEqual(ts, datetime(2026, 12, 23, 10, 0, 4))
        self.assertIsNone(parse_timestamp("no timestamp here"))


class TestScan(unittest.TestCase):
    def test_min_level_filter(self):
        res = scan_lines(SAMPLE, min_rank=level_rank("ERROR"))
        levels = [e.level for e in res.entries]
        self.assertEqual(levels, ["ERROR", "FATAL"])
        self.assertEqual(res.level_counts, {"ERROR": 1, "FATAL": 1})

    def test_keyword_or_match(self):
        res = scan_lines(SAMPLE, keywords=["orders", "crashed"])
        self.assertEqual(res.total, 2)

    def test_case_sensitive(self):
        res = scan_lines(SAMPLE, keywords=["FATAL"], case_sensitive=True)
        self.assertEqual(res.total, 1)
        res_ci = scan_lines(SAMPLE, keywords=["fatal"], case_sensitive=False)
        self.assertEqual(res_ci.total, 1)

    def test_time_window(self):
        since = datetime(2026, 12, 23, 10, 0, 3)
        until = datetime(2026, 12, 23, 10, 0, 5)
        res = scan_lines(SAMPLE, since=since, until=until)
        self.assertEqual(res.total, 3)  # 10:00:03, 04, 05

    def test_lines_without_ts_excluded_when_window_set(self):
        res = scan_lines(["INFO no timestamp"], since=datetime(2026, 1, 1))
        self.assertEqual(res.total, 0)

    def test_summary_counts(self):
        res = scan_lines(SAMPLE)
        self.assertEqual(res.total, 5)
        self.assertEqual(res.level_counts["INFO"], 1)
        self.assertEqual(res.level_counts["DEBUG"], 1)
        self.assertEqual(res.level_counts["WARN"], 1)


if __name__ == "__main__":
    unittest.main()
