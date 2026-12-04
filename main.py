"""Ship the final-edition headline entry for the make.fun headline bounty.

Validates entry.txt against the gate (UTF-8, one line, 1..200 chars) and
copies it into $MAKEFUN_OUTPUT_DIR, printing a JSON receipt.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

BOUNTY = "u-jackxyz72-the-headline-from-crypto-s-last-day-7da6dd4c"
LIMIT = 200
SOURCE = Path(__file__).resolve().parent / "entry.txt"


def load_line(path: Path) -> str:
    raw = path.read_bytes()
    return raw.decode("utf-8").strip()


def validate(line: str) -> dict:
    problems = []
    if not line.strip():
        problems.append("blank entry")
    if "\n" in line:
        problems.append("multi-line entry")
    if len(line) > LIMIT:
        problems.append("too long: %d > %d" % (len(line), LIMIT))
    return {"length": len(line), "problems": problems}


def publish(line: str) -> Path:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "out")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_text(line + "\n", encoding="utf-8", newline="\n")
    return target


def main() -> int:
    if not SOURCE.exists():
        print(json.dumps({"error": "entry.txt missing", "bounty": BOUNTY}))
        return 1
    line = load_line(SOURCE)
    report = validate(line)
    report["bounty"] = BOUNTY
    report["utf8_bytes"] = len(line.encode("utf-8"))
    if report["problems"]:
        report["verdict"] = "invalid"
        print(json.dumps(report))
        return 1
    dest = publish(line)
    report["verdict"] = "ok"
    report["written"] = str(dest)
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
