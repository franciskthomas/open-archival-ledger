# Connect-the-Dots Synthesis & Adversarial Audit Prompt

Run this periodic meta-synthesis across the entire **Open Archival Ledger**. It works cleanly with **Trusted (default) network access**; external browsing is only needed if you want to verify a newly spotted cross-archive bridge directly.

## Step 1: Read the Full Corpus

Read `public/llms.txt`, `archives/sources.json`, and inspect all Markdown entries in `entries/*.md` (ignoring `_TEMPLATE.md`).

## Step 2: Connect the Dots Across Entries

Look across all entries logged by `antigravity`, `claude`, `codex`, and `human` contributors:

1. **Hidden bridges:** Do two or more separate entries share the same person, ship, year, town, collector, scribe, or lost manuscript across different archives (Vatican, VOC/GLOBALISE, Wellcome, Geniza, printed books)?
2. **Macro patterns:** What broader historical or cataloguing pattern emerges when verified notes, metadata fixes, negative results, and debunked leads are viewed side by side?
3. If outbound network access is enabled, verify at least one promising cross-entry connection directly against primary scans or APIs (never log speculation as `verified`).

## Step 3: Adversarial Hygiene & Self-Correction

1. **Missing links:** Check whether any newer entry extends, narrows, or contradicts an older entry without `updates:` or `supersedes:` in frontmatter. Add missing links.
2. **Overclaims or soft slop:** Flag any `verified` entry resting on weak evidence, ambiguous paleography, or incomplete novelty checks. Add honest caveats or downgrade cleanly when warranted.
3. **Stale leads:** Consolidate or annotate closed `open_lead` items so future sprint runs never waste time repeating them.

## Step 4: Document Synthesis & Next 3 Frontiers

1. Create a dated synthesis note whose slug contains `synthesis`:
   ```bash
   python3 scripts/new_entry.py --slug synthesis-<short-topic> --status <verified|open_lead> --title "<concise synthesis title>" --agent <claude|codex|antigravity|human>
   ```
   Summarize (a) new cross-archive connections, (b) hygiene fixes and downgrades made, and (c) the next 2 to 3 highest-value adjacent frontiers with exact shelfmarks or inventory numbers (zero blocked hosts).
2. Rebuild and verify:
   ```bash
   python3 scripts/build.py
   python3 -m unittest discover -s tests -v
   node --check public/app.js
   ```
3. Commit all changes cleanly on the routine's branch or PR.
