#!/usr/bin/env python3
"""Synchronize the canonical skill into each supported project's discovery path."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "sunge-wenbi"
DESTINATIONS = (
    ROOT / ".agents" / "skills" / "sunge-wenbi",
    ROOT / ".claude" / "skills" / "sunge-wenbi",
    ROOT / ".grok" / "skills" / "sunge-wenbi",
)
MARKER = ".sunge-wenbi-sync.json"


def source_files() -> list[Path]:
    return sorted(path for path in SOURCE.rglob("*") if path.is_file())


def ensure_within(path: Path, parent: Path) -> None:
    path.resolve().relative_to(parent.resolve())


def sync_destination(destination: Path, files: list[Path]) -> int:
    ensure_within(destination, ROOT)
    destination.mkdir(parents=True, exist_ok=True)
    relative_names = {path.relative_to(SOURCE).as_posix() for path in files}
    marker_path = destination / MARKER
    old_names: set[str] = set()
    if marker_path.exists():
        try:
            old_names = set(json.loads(marker_path.read_text(encoding="utf-8")).get("files", []))
        except (OSError, ValueError, TypeError):
            old_names = set()
    for stale in old_names - relative_names:
        stale_path = destination / stale
        ensure_within(stale_path, destination)
        if stale_path.is_file():
            stale_path.unlink()
    for source in files:
        relative = source.relative_to(SOURCE)
        target = destination / relative
        ensure_within(target, destination)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    marker_path.write_text(
        json.dumps({"source": "sunge-wenbi", "files": sorted(relative_names)}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return len(files)


def main(argv: list[str] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args(argv)
    files = source_files()
    if not files:
        payload = json.dumps({"ok": False, "error": "canonical source is empty"}, ensure_ascii=False) + "\n"
        sys.stdout.buffer.write(payload.encode("utf-8"))
        return 1
    counts = {str(destination.relative_to(ROOT)): sync_destination(destination, files) for destination in DESTINATIONS}
    payload = json.dumps({"ok": True, "source_files": len(files), "destinations": counts}, ensure_ascii=False, sort_keys=True) + "\n"
    sys.stdout.buffer.write(payload.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
