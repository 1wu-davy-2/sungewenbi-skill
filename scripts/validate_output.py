#!/usr/bin/env python3
"""Deterministically validate a generated draft's length and fact ledger."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Optional


NUMBER_RE = re.compile(r"(?<![A-Za-z])\d+(?:[.,]\d+)?%?(?![A-Za-z])")


def visible_chars(text: str) -> str:
    """Return text with whitespace removed; punctuation and Latin remain countable."""
    return "".join(char for char in text if not char.isspace())


def cjk_count(text: str) -> int:
    return sum("\u3400" <= char <= "\u9fff" for char in text)


def load_facts(path: Optional[Path]) -> dict[str, Any]:
    if path is None:
        return {}
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    if not isinstance(payload, dict):
        raise ValueError("facts JSON must be an object")
    return payload


def validate(text: str, target: int, tolerance: float, facts: dict[str, Any]) -> dict[str, Any]:
    compact = visible_chars(text)
    lower = int(round(target * (1 - tolerance)))
    upper = int(round(target * (1 + tolerance)))
    required = [str(item) for item in facts.get("required", [])]
    forbidden = [str(item) for item in facts.get("forbidden", [])]
    allowed_numbers = {str(item) for item in facts.get("allowed_numbers", [])}
    missing = [item for item in required if item not in text]
    forbidden_matches = [item for item in forbidden if item in text]
    numbers_found = NUMBER_RE.findall(compact)
    unexpected_numbers = sorted(
        {item for item in numbers_found if allowed_numbers and item not in allowed_numbers},
        key=lambda item: (float(item.rstrip("%")) if item.rstrip("%").replace(".", "", 1).isdigit() else float("inf"), item),
    )
    result: dict[str, Any] = {
        "ok": bool(compact) and lower <= len(compact) <= upper and not missing and not forbidden_matches and not unexpected_numbers,
        "visible_chars": len(compact),
        "cjk_chars": cjk_count(compact),
        "target": target,
        "tolerance": tolerance,
        "lower_bound": lower,
        "upper_bound": upper,
        "missing_facts": missing,
        "forbidden_matches": forbidden_matches,
        "numbers_found": numbers_found,
        "unexpected_numbers": unexpected_numbers,
    }
    return result


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="UTF-8 draft file")
    parser.add_argument("--target", type=int, default=6000)
    parser.add_argument("--tolerance", type=float, default=0.05)
    parser.add_argument("--facts", type=Path)
    args = parser.parse_args(argv)
    try:
        text = args.output.read_text(encoding="utf-8")
        facts = load_facts(args.facts)
        if args.target <= 0 or args.tolerance < 0 or args.tolerance >= 1:
            raise ValueError("target must be positive and tolerance must be in [0, 1)")
        result = validate(text, args.target, args.tolerance, facts)
    except (OSError, UnicodeError, ValueError, json.JSONDecodeError) as exc:
        result = {"ok": False, "error": str(exc)}
    payload = json.dumps(result, ensure_ascii=False, sort_keys=True) + "\n"
    sys.stdout.buffer.write(payload.encode("utf-8"))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
