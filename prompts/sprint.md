# Archival Sprint Routine Prompt (Cloud-Safe)

Execute one focused, primary-source-verified research sprint for **Open Archival Ledger**. This prompt works identically in Claude Code Cloud Routines, OpenAI Codex Cloud, and local runs.

## Step 1: Orient (Never Repeat Prior Work)

Run:

```bash
python3 scripts/routine_check.py
```

Read `AGENTS.md`, `CLAUDE.md`, `public/llms.txt`, and `archives/sources.json`.

- If `routine_check.py` reports `synthesis_due: true` (10 or more new non-synthesis entries since the last synthesis entry), switch to `prompts/synthesis.md` for this run instead of a regular sprint.
- Never repeat checks listed under `Negative result`, `Debunked`, or `Open leads already updated by newer notes` in `public/llms.txt`.
- Never query, retry, or bypass any `blocked_waf` or `borrow_only_or_offline` host listed in `archives/sources.json`.

## Step 2: Pick One Concrete Target

Choose **one** finite, completable target for this run:

- **Option A:** Advance or close one entry listed under `active_open_leads` by `routine_check.py` (for example: inspect a digitized manuscript, an unexamined VOC inventory volume, or verify a catalogue cross-reference).
- **Option B:** Step one link adjacent inside an open archive (`digi.vatlib.it`, `api.wellcomecollection.org`, `iiif.wellcomecollection.org`, `service.archief.nl`, `globalise.nl`, `archive.org`, `raw.githubusercontent.com/princetongenizalab/pgp-metadata`, `ml.wikisource.org`, `www.nationaalarchief.nl`, `hdl.handle.net`) looking for unindexed Kerala, Indian Ocean, or related cross-archive links.

## Step 3: Primary-Source Verification & Self-Critic Pass

- Inspect actual manuscript images, scan crops, API JSON, or verbatim printed OCR. Never extrapolate or invent shelfmarks, readings, quotes, or URLs.
- Mark every uncertain paleographic reading honestly as `[?]`.
- Before using `verified` or `metadata_fix`, run a quick prior-literature check so known printed catalogue facts are not logged as new discoveries, and confirm every direct evidence URL returns HTTP 200.
- If a check returns zero hits or disproves an earlier claim (including ours), log it proudly as `negative_result` or `debunked` so future runs do not repeat it.

## Step 4: Append, Validate & Finish

1. Scaffold 1 or 2 crisp entries:
   ```bash
   python3 scripts/new_entry.py --slug <short-kebab-slug> --status <verified|metadata_fix|open_lead|negative_result|debunked> --title "<concise factual title>" --agent <claude|codex|antigravity|human>
   ```
2. Write clear, self-contained prose for third-party human readers:
   - Zero private local paths (`/Users/`, `file://`, `data/raw/`, `data/discovery/`, `kerala-archive-gazetteer`).
   - Zero `TODO` or `TBD` placeholders.
   - Include direct clickable primary URLs, honest caveats, and a `Do not repeat` section.
   - Add `updates: ["OLD-ID"]` or `supersedes: ["OLD-ID"]` whenever extending, correcting, or answering an earlier entry.
3. Update `archives/sources.json` if you tested a new endpoint or hit a new WAF/borrow block.
4. Rebuild and verify:
   ```bash
   python3 scripts/build.py
   python3 -m unittest discover -s tests -v
   node --check public/app.js
   ```
5. Commit your changes cleanly (including regenerated `public/data/ledger.json`, `public/llms.txt`, `public/entry/*.html`, `public/sitemap.xml`, and `public/robots.txt`) on the routine's branch or PR.
