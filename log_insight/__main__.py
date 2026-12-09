from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path


def parse_timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a timezone")
    return parsed


def analyze(path: Path, since: datetime | None = None, top: int = 5) -> dict:
    levels: Counter[str] = Counter()
    services: Counter[str] = Counter()
    errors: Counter[str] = Counter()
    invalid: list[int] = []
    total = 0

    with path.open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
                if not isinstance(item, dict):
                    raise ValueError("event must be an object")
                timestamp = parse_timestamp(item["timestamp"])
                level = str(item["level"]).strip().upper()
                service = str(item["service"]).strip()
                message = str(item["message"]).strip()
                if not level or not service or not message:
                    raise ValueError("empty required field")
            except (ValueError, TypeError, KeyError, json.JSONDecodeError):
                invalid.append(number)
                continue

            if since is not None and timestamp < since:
                continue
            total += 1
            levels[level] += 1
            services[service] += 1
            if level in {"ERROR", "CRITICAL"}:
                errors[message] += 1

    return {
        "events": total,
        "levels": dict(sorted(levels.items())),
        "services": dict(sorted(services.items())),
        "top_errors": [
            {"message": message, "count": count}
            for message, count in errors.most_common(top)
        ],
        "invalid_lines": invalid,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize JSONL application logs")
    parser.add_argument("file", type=Path, help="Path to a JSON Lines log")
    parser.add_argument("--since", type=parse_timestamp, help="ISO 8601 timestamp with timezone")
    parser.add_argument("--top", type=int, default=5, help="Number of recurring errors to show")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be at least 1")
    try:
        result = analyze(args.file, args.since, args.top)
    except OSError as exc:
        parser.error(str(exc))

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Events: {result['events']}")
        print("Levels: " + ", ".join(f"{k}={v}" for k, v in result["levels"].items()))
        print("Services: " + ", ".join(f"{k}={v}" for k, v in result["services"].items()))
        print("Recurring errors:")
        for item in result["top_errors"]:
            print(f"  {item['count']} × {item['message']}")
        if result["invalid_lines"]:
            print("Invalid lines: " + ", ".join(map(str, result["invalid_lines"])), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
