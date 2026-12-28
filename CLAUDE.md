# Claude Code Instructions

Follow `AGENTS.md` in this repository. Before starting any archival research or proposing a new lead, read `public/llms.txt` and `archives/sources.json` so you do not repeat verified negative checks, debunked claims, or requests to blocked hosts.

## Standard Append Workflow

```bash
python3 scripts/new_entry.py --slug your-slug --status <verified|metadata_fix|open_lead|negative_result|debunked> --title "Clear title" --agent claude
# edit entries/YYYY-MM-DD-your-slug.md with primary evidence and direct links
python3 scripts/build.py
python3 -m unittest discover -s tests -v
```

## Cloud Routines

- **Sprint routine:** Read and follow `prompts/sprint.md` as `--agent claude`.
- **Weekly synthesis routine:** Read and follow `prompts/synthesis.md` as `--agent claude` (works with Trusted/default network access).
- Start every automated run with `python3 scripts/routine_check.py`.

## Guardrails

- When your new entry extends, corrects, or closes an earlier entry, add `updates: ["OLD-ID"]` or `supersedes: ["OLD-ID"]` in frontmatter so reverse banners appear automatically.
- Never cite private local paths or sibling folders (`/Users/`, `file://`, `data/raw/`, `data/discovery/`, `kerala-archive-gazetteer`) inside `entries/*.md`; `build.py` rejects them.
- Keep `public/index.html`, `public/styles.css`, and `public/app.js` static and dependency-free for Vercel (`outputDirectory: "public"`).
- Always run `python3 scripts/build.py` so `public/entry/*.html`, `public/data/ledger.json`, `public/llms.txt`, and `public/sitemap.xml` stay in sync.
- Never delete debunked or negative entries; keeping dead ends visible is the whole point of this ledger.
