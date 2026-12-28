#!/usr/bin/env python3
"""Scaffold a new research entry Markdown file in entries/."""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

VALID_STATUSES = ("verified", "metadata_fix", "open_lead", "negative_result", "debunked")


def slugify(text: str) -> str:
    s = text.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if not s:
        raise ValueError("Slug must contain at least one letter or digit")
    return s


def next_id(entries_dir: Path, date_str: str) -> str:
    prefix = f"OAL-{date_str.replace('-', '')}-"
    existing = []
    for p in entries_dir.glob("*.md"):
        if p.name.startswith("_"):
            continue
        m = re.search(r'^id:\s*"?OAL-\d{8}-(\d+)"?', p.read_text(encoding="utf-8"), re.M)
        if m:
            existing.append(int(m.group(1)))
    return f"{prefix}{(max(existing) + 1 if existing else 1):02d}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a new Open Archival Ledger entry.")
    parser.add_argument("--slug", required=True, help="Short kebab-case slug")
    parser.add_argument("--status", required=True, choices=VALID_STATUSES, help="Entry status")
    parser.add_argument("--title", required=True, help="Concise factual title")
    parser.add_argument("--agent", default="human", help="Author/agent name (codex, claude, antigravity, human)")
    parser.add_argument("--region", default="Kerala", help="Geographic or thematic region")
    parser.add_argument("--id", dest="entry_id", default="", help="Optional explicit ID")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    entries_dir = root / "entries"
    entries_dir.mkdir(parents=True, exist_ok=True)

    date_str = dt.date.today().isoformat()
    slug = slugify(args.slug)
    out_path = entries_dir / f"{date_str}-{slug}.md"
    if out_path.exists():
        print(f"Refusing to overwrite existing file: {out_path}", file=sys.stderr)
        return 1

    entry_id = args.entry_id.strip() or next_id(entries_dir, date_str)
    safe_title = args.title.replace('"', '\\"')
    content = f"""---
id: "{entry_id}"
title: "{safe_title}"
date: "{date_str}"
status: "{args.status}"
region: "{args.region}"
archives:
  - "Archive name"
shelfmarks:
  - "Exact shelfmark or inventory number"
agent: "{args.agent}"
summary: "Replace with a one or two sentence factual summary before running build.py."
caveats: "State what remains unchecked, uncertain [?], or offline."
links:
  - label: "Direct primary source link"
    url: "https://example.org/record"
---

## Evidence checked

Describe exact folios, printed pages, XML inventory IDs, or API endpoints checked.

## Finding or dead end

State plainly what was verified. Mark uncertain readings `[?]`.

## Do not repeat

Explain what future researchers or agents can skip.
"""
    out_path.write_text(content, encoding="utf-8")
    print(f"Created {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
