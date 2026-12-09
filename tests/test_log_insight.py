import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from log_insight.__main__ import analyze, parse_timestamp


class LogInsightTests(unittest.TestCase):
    def test_summary_and_invalid_lines(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            rows = [
                {"timestamp": "2026-12-01T10:00:00Z", "level": "error", "service": "api", "message": "Timeout"},
                {"timestamp": "2026-12-01T10:01:00Z", "level": "ERROR", "service": "api", "message": "Timeout"},
                {"timestamp": "2026-12-01T10:02:00Z", "level": "INFO", "service": "worker", "message": "Ready"},
            ]
            path.write_text("\n".join(json.dumps(row) for row in rows) + "\nnot json\n", encoding="utf-8")
            result = analyze(path)
            self.assertEqual(result["events"], 3)
            self.assertEqual(result["levels"], {"ERROR": 2, "INFO": 1})
            self.assertEqual(result["top_errors"], [{"message": "Timeout", "count": 2}])
            self.assertEqual(result["invalid_lines"], [4])

    def test_since_filter(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            path.write_text(
                '\n'.join([
                    '{"timestamp":"2026-12-01T09:00:00Z","level":"INFO","service":"api","message":"Old"}',
                    '{"timestamp":"2026-12-01T10:00:00Z","level":"ERROR","service":"api","message":"New"}',
                ]), encoding="utf-8")
            result = analyze(path, datetime(2026, 12, 1, 10, tzinfo=timezone.utc))
            self.assertEqual(result["events"], 1)
            self.assertEqual(result["top_errors"][0]["message"], "New")

    def test_timestamp_needs_timezone(self):
        with self.assertRaises(ValueError):
            parse_timestamp("2026-12-01T10:00:00")


if __name__ == "__main__":
    unittest.main()
