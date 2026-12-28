#!/usr/bin/env python3
"""Zero-dependency pre-flight status checker for automated archival routines."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    ledger_path = root / "public" / "data" / "ledger.json"
    sources_path = root / "archives" / "sources.json"

    if not ledger_path.exists():
        print("public/data/ledger.json missing. Run: python3 scripts/build.py", file=sys.stderr)
        return 1

    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    sources = json.loads(sources_path.read_text(encoding="utf-8")).get("sources", [])
    entries = ledger.get("entries", [])

    # Sort chronologically by (date, file) ascending to count non-synthesis entries since last synthesis
    ordered = sorted(entries, key=lambda e: (e["date"], e["file"]))
    last_syn_idx = -1
    for i, e in enumerate(ordered):
        if "synthesis" in e.get("slug", "").lower():
            last_syn_idx = i

    entries_since_synthesis = len(ordered) - (last_syn_idx + 1)
    synthesis_due = entries_since_synthesis >= 10

    active_leads = [
        {"id": e["id"], "title": e["title"], "url": e["url"]}
        for e in entries
        if e["status"] == "open_lead" and not e.get("updated_by") and not e.get("superseded_by")
    ]
    blocked_hosts = [
        {"id": s["id"], "name": s["name"], "url": s["url"]}
        for s in sources
        if s.get("access_status") == "blocked_waf"
    ]

    report = {
        "total_entries": ledger["counts"]["total"],
        "counts": ledger["counts"],
        "last_synthesis": ordered[last_syn_idx]["id"] if last_syn_idx >= 0 else None,
        "entries_since_synthesis": entries_since_synthesis,
        "synthesis_due": synthesis_due,
        "recommended_prompt": "prompts/synthesis.md" if synthesis_due else "prompts/sprint.md",
        "active_open_leads": active_leads,
        "blocked_waf_hosts": blocked_hosts,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
