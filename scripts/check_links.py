#!/usr/bin/env python3
"""Check that relative Markdown links resolve to existing files. Exit 1 on failure."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__"}


def main() -> int:
    broken: list[str] = []
    for md in sorted(ROOT.rglob("*.md")):
        if any(part in SKIP_DIRS for part in md.parts):
            continue
        text = md.read_text(encoding="utf-8")
        for m in LINK_RE.finditer(text):
            url = m.group(2).strip()
            if url.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = url.split("#", 1)[0]
            if not path_part:
                continue
            target = (md.parent / path_part).resolve()
            try:
                target.relative_to(ROOT)
            except ValueError:
                broken.append(f"{md.relative_to(ROOT)}: {url} (escapes repo)")
                continue
            if not target.exists():
                broken.append(f"{md.relative_to(ROOT)}: {url}")
    if broken:
        print(f"Broken relative Markdown links ({len(broken)}):", file=sys.stderr)
        for line in broken:
            print(f"  {line}", file=sys.stderr)
        return 1
    print("All relative Markdown links resolve.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
