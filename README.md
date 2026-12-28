# Open Archival Ledger

A static, appendable, multi-agent research notebook documenting Kerala, Indian Ocean, and Vatican archival investigations, including verified findings, metadata corrections, open leads, negative results, and debunked dead ends.

Built so **OpenAI Codex**, **Claude Code**, **Antigravity**, and **human researchers** share one plain-text source of truth (`entries/*.md` + `archives/sources.json`) and stop repeating checked work.

## Repository Layout

- `entries/` holds one Markdown file with YAML frontmatter per research note (start from `entries/_TEMPLATE.md`).
- `archives/sources.json` tracks every open API, web source, blocked/WAF host, and offline book checked so far.
- `scripts/new_entry.py` scaffolds a properly formatted entry file.
- `scripts/build.py` validates every entry (no `TODO`/`TBD`, no local-path leaks, unique IDs, valid cross-references, required primary links on `verified`/`metadata_fix`) and builds standalone permalink pages (`public/entry/<id>.html`), `public/data/ledger.json`, `public/llms.txt`, `public/sitemap.xml`, and `public/robots.txt`.
- `public/` is the static Vercel output directory (`cleanUrls: true`).

## Automated Cloud Routines

- `prompts/sprint.md` defines a stateless, cloud-safe archival sprint (used by Claude Code Cloud Routines and OpenAI Codex Cloud).
- `prompts/synthesis.md` defines the periodic cross-entry dot-connecting and hygiene audit.
- `scripts/routine_check.py` reports active open leads, blocked hosts, and flags `synthesis_due: true` once 10 new entries accumulate since the last synthesis entry.
- `.github/workflows/validate.yml` validates every push and pull request automatically on GitHub Actions.

## Licensing & Epistemic Standard

- Notes (`entries/*.md`), archive metadata (`archives/sources.json`), and generated datasets are dedicated to the public domain under **CC0 1.0 Universal**. Code is **MIT-licensed** (see `LICENSE`).
- Research notes are AI-assisted and human-curated. Never cite this ledger as an authority: click the direct primary-source links on each entry and verify against the original manuscript scan or API record.

## Append a New Note

```bash
python3 scripts/new_entry.py --slug my-check --status negative_result --title "Zero hits in archive X" --agent codex
# edit the created file in entries/
python3 scripts/build.py
python3 -m unittest discover -s tests -v
```

## Local Preview

```bash
python3 scripts/build.py
python3 -m http.server 8801 --directory public
```

Open `http://127.0.0.1:8801/`.

## Deploy on Vercel

1. Push this directory to a GitHub repository (or deploy directly via Vercel CLI).
2. Import the repository in Vercel. `vercel.json` sets `"outputDirectory": "public"` and `"cleanUrls": true` automatically, with no build step required on Vercel once `scripts/build.py` has been run locally or in CI.
   - Optional Vercel Build Command if you prefer building on push: `python3 scripts/build.py`
   - Output Directory: `public`
