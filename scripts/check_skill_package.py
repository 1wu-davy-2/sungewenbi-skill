#!/usr/bin/env python3
"""Check portable metadata, references, eval data, and generated copy drift."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "sunge-wenbi"
DESTINATIONS = (
    ROOT / ".agents" / "skills" / "sunge-wenbi",
    ROOT / ".claude" / "skills" / "sunge-wenbi",
    ROOT / ".grok" / "skills" / "sunge-wenbi",
)
MARKER = ".sunge-wenbi-sync.json"
ALLOWED_FRONTMATTER = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
REQUIRED_SOURCE_FILES = {
    "SKILL.md",
    "references/voice.md",
    "references/essay.md",
    "references/twitter.md",
    "references/examples.md",
    "references/sources.md",
    "references/safety.md",
    "agents/openai.yaml",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_map(root: Path) -> dict[str, Path]:
    return {
        path.relative_to(root).as_posix(): path
        for path in root.rglob("*")
        if path.is_file() and path.name != MARKER
    }


def frontmatter(text: str) -> tuple[set[str], dict[str, str]]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter")
    parts = text.split("---\n", 2)
    if len(parts) != 3:
        raise ValueError("SKILL.md frontmatter must close with ---")
    values: dict[str, str] = {}
    keys: set[str] = set()
    for line in parts[1].splitlines():
        if line and not line[0].isspace() and ":" in line:
            key, value = line.split(":", 1)
            keys.add(key.strip())
            values[key.strip()] = value.strip().strip('"')
    return keys, values


def check() -> dict[str, Any]:
    errors: list[str] = []
    skill_path = SOURCE / "SKILL.md"
    source_files = source_map(SOURCE)
    try:
        skill_text = skill_path.read_text(encoding="utf-8")
        keys, values = frontmatter(skill_text)
        unknown = sorted(keys - ALLOWED_FRONTMATTER)
        if unknown:
            errors.append(f"unknown frontmatter keys: {', '.join(unknown)}")
        if values.get("name") != "sunge-wenbi":
            errors.append("frontmatter name must be sunge-wenbi")
        if len(values.get("description", "")) > 1024:
            errors.append("description exceeds 1024 characters")
        compatibility = values.get("compatibility", "")
        if len(compatibility) > 500:
            errors.append("compatibility exceeds 500 characters")
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append(str(exc))
        skill_text = ""
    missing_required = sorted(REQUIRED_SOURCE_FILES - set(source_files))
    if missing_required:
        errors.append("missing source files: " + ", ".join(missing_required))
    for relative, path in source_files.items():
        try:
            path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"invalid UTF-8 in {relative}: {exc}")
    for link in re.findall(r"\]\((references/[^)]+)\)", skill_text):
        if link not in source_files:
            errors.append(f"broken reference link: {link}")
    eval_path = ROOT / "evals" / "evals.json"
    if eval_path.exists():
        try:
            payload = json.loads(eval_path.read_text(encoding="utf-8"))
            if not isinstance(payload, list) or len(payload) < 5:
                errors.append("evals/evals.json must contain at least five cases")
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            errors.append(f"invalid evals/evals.json: {exc}")
    else:
        errors.append("missing evals/evals.json")
    copy_drift: list[str] = []
    for destination in DESTINATIONS:
        label = destination.relative_to(ROOT).as_posix()
        destination_files = source_map(destination) if destination.exists() else {}
        if not destination.exists():
            copy_drift.append(f"{label}: directory missing")
            continue
        for relative, source in source_files.items():
            target = destination_files.get(relative)
            if target is None:
                copy_drift.append(f"{label}/{relative}: missing")
            elif sha256(source) != sha256(target):
                copy_drift.append(f"{label}/{relative}: changed")
        for relative in sorted(set(destination_files) - set(source_files)):
            copy_drift.append(f"{label}/{relative}: unexpected")
    return {
        "ok": not errors and not copy_drift,
        "errors": errors,
        "copy_drift": copy_drift,
        "source_files": sorted(source_files),
    }


def main() -> int:
    result = check()
    payload = json.dumps(result, ensure_ascii=False, sort_keys=True) + "\n"
    sys.stdout.buffer.write(payload.encode("utf-8"))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
