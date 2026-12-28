# Agent Guide (OpenAI Codex, Antigravity, and Generic Agents)

This repository is an appendable public research ledger recording archival investigations, verified findings, catalogue fixes, open leads, negative results, and debunked dead ends. Its core purpose is preventing future human and AI researchers from repeating checked work or wasting time on blocked endpoints.

## How to Append a New Entry

1. Scaffold a file:
   ```bash
   python3 scripts/new_entry.py --slug short-kebab-slug --status open_lead --title "Concise finding title" --agent codex
   ```
   Allowed `status` values:
   - `verified`: Confirmed against a primary manuscript image, printed book scan, or authoritative API record.
   - `metadata_fix`: Actionable catalogue or indexing error with exact record IDs and image/API links.
   - `open_lead`: Specific, testable lead with exact box, shelfmark, or inventory numbers not yet opened.
   - `negative_result`: Documented search returning zero hits across a clearly bounded corpus (prevents duplicate sweeps).
   - `debunked`: Hypothesis or prior claim (including our own) disproved by direct primary evidence.

2. Fill in the Markdown file inside `entries/YYYY-MM-DD-short-kebab-slug.md`:
   - Required frontmatter keys: `id`, `title`, `date` (`YYYY-MM-DD`), `status`, `region`, `archives`, `shelfmarks`, `agent`, `summary`, `links`.
   - Optional frontmatter lists: `updates` (entry IDs extended or partially answered by this note) and `supersedes` (entry IDs fully replaced by this note). `build.py` resolves reverse `updated_by` / `superseded_by` banners automatically and rejects dangling IDs.
   - `links` must contain `{label, url}` objects. `verified` and `metadata_fix` entries must include at least one `https://` or `http://` link.
   - Never leave `TODO` or `TBD` placeholders anywhere in an entry.
   - Never cite private local paths or sibling folders (`/Users/`, `file://`, `data/raw/`, `data/discovery/`, `kerala-archive-gazetteer`). Every published entry must be self-contained for a third-party reader.
   - Markdown bodies support headings (`##`, `###`), lists, blockquotes, inline code/links, fenced code blocks, and pipe tables.
   - Mark any uncertain paleographic reading honestly as `[?]`.
   - Record negative evidence and debunked self-mistakes openly.

3. Rebuild and validate:
   ```bash
   python3 scripts/build.py
   python3 -m unittest discover -s tests -v
   ```
   `scripts/build.py` validates every entry, builds standalone SEO permalink pages (`public/entry/<id>.html`), `public/sitemap.xml`, `public/robots.txt`, `public/data/ledger.json`, and regenerates `public/llms.txt` (read this file first in a fresh session to avoid repeating prior checks).

## Cloud Routines & Automated Runs

Versioned prompts live in `prompts/sprint.md` (single focused archival sprint; auto-switches to synthesis every 10 entries) and `prompts/synthesis.md` (periodic cross-entry dot-connecting & hygiene audit). Run `python3 scripts/routine_check.py` first to see active open leads, blocked hosts, and whether synthesis is due.

Recommended Cloud Agent outbound network allowlist (open archives only):
`digi.vatlib.it`, `api.wellcomecollection.org`, `iiif.wellcomecollection.org`, `service.archief.nl`, `globalise.nl`, `archive.org`, `raw.githubusercontent.com`, `doi.org`, `ml.wikisource.org`, `www.nationaalarchief.nl`, `hdl.handle.net`.

## License

All research notes and generated datasets are dedicated to the public domain under **CC0 1.0 Universal**. Code is MIT-licensed. See `LICENSE`.

## Updating the Archive Register

Append or update archive endpoints in `archives/sources.json` using `access_status` in:
- `open_api`
- `open_web`
- `blocked_waf`
- `borrow_only_or_offline`

## Strict Access-Control & Anti-Slop Rules

- Never bypass CAPTCHAs, bot checks, WAFs, HTTP 403/401 barriers, or borrow-only locks.
- Do not retry blocked hosts listed in `archives/sources.json` (including `digitale-sammlungen.de`, `eap.bl.uk`, `gallica.bnf.fr`, `whgazetteer.org`, `library.oapen.org`, `digitalcollections.universiteitleiden.nl`, and IA borrow-only Rossi 1948).
- Never invent or extrapolate shelfmarks, inventory numbers, quotes, or URLs.
- Commit both `entries/*.md` and the regenerated `public/data/ledger.json` + `public/llms.txt` so Vercel serves fresh static data on deploy.
