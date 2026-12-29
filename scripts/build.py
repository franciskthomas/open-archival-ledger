#!/usr/bin/env python3
"""Zero-dependency validator and static builder for Open Archival Ledger."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED_KEYS = (
    "id",
    "title",
    "date",
    "status",
    "region",
    "archives",
    "shelfmarks",
    "agent",
    "summary",
    "links",
)

VALID_STATUSES = (
    "verified",
    "metadata_fix",
    "open_lead",
    "negative_result",
    "debunked",
)

STATUS_LABELS = {
    "verified": "Verified",
    "metadata_fix": "Metadata fix",
    "open_lead": "Open lead",
    "negative_result": "Negative result",
    "debunked": "Debunked",
}

VALID_ARCHIVE_ACCESS = {
    "open_api",
    "open_web",
    "blocked_waf",
    "borrow_only_or_offline",
}

FORBIDDEN_LOCAL_PATTERNS = (
    "/Users/",
    "file://",
    "data/raw/",
    "data/discovery/",
    "kerala-archive-gazetteer",
)

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TODO_RE = re.compile(r"\b(?:TODO|TBD)\b")
TABLE_SEP_RE = re.compile(r"^\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?$")


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
        inner = value[1:-1]
        if value[0] == '"':
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        else:
            inner = inner.replace("''", "'")
        return inner
    return value


def parse_frontmatter(text: str, source_name: str = "<string>") -> tuple[dict[str, Any], str]:
    """Parse a clean YAML-subset frontmatter block without external dependencies."""
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        raise ValueError(f"{source_name}: missing opening '---' frontmatter fence")
    lines = text.splitlines()
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        raise ValueError(f"{source_name}: missing closing '---' frontmatter fence")

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :]).strip()

    data: dict[str, Any] = {}
    i = 0
    while i < len(fm_lines):
        raw = fm_lines[i]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if ":" not in raw or raw.startswith(" ") or raw.startswith("\t"):
            raise ValueError(f"{source_name}: unexpected frontmatter line {i + 2}: {raw!r}")
        key, rest = raw.split(":", 1)
        key = key.strip()
        rest = rest.strip()

        if rest in ("|", ">"):
            block_lines: list[str] = []
            i += 1
            while i < len(fm_lines):
                nxt = fm_lines[i]
                if nxt.startswith("  ") or nxt.startswith("\t") or not nxt.strip():
                    block_lines.append(nxt.strip() if rest == ">" else nxt[2:] if nxt.startswith("  ") else nxt)
                    i += 1
                else:
                    break
            data[key] = (" ".join(x for x in block_lines if x)).strip() if rest == ">" else "\n".join(block_lines).strip()
            continue

        if rest == "[]":
            data[key] = []
            i += 1
            continue

        if rest.startswith("[") and rest.endswith("]"):
            inner = rest[1:-1].strip()
            data[key] = [_unquote(part) for part in inner.split(",") if part.strip()] if inner else []
            i += 1
            continue

        if rest != "":
            data[key] = _unquote(rest)
            i += 1
            continue

        items: list[Any] = []
        i += 1
        while i < len(fm_lines):
            nxt = fm_lines[i]
            nst = nxt.strip()
            if not nst or nst.startswith("#"):
                i += 1
                continue
            if nst.startswith("- "):
                item_content = nst[2:].strip()
                if ":" in item_content and not (
                    item_content.startswith('"') or item_content.startswith("'") or item_content.startswith("http")
                ):
                    ik, iv = item_content.split(":", 1)
                    obj: dict[str, str] = {ik.strip(): _unquote(iv)}
                    i += 1
                    while i < len(fm_lines):
                        sub = fm_lines[i]
                        sst = sub.strip()
                        if not sst:
                            i += 1
                            continue
                        if sub.startswith("    ") and ":" in sst and not sst.startswith("- "):
                            sk, sv = sst.split(":", 1)
                            obj[sk.strip()] = _unquote(sv)
                            i += 1
                        elif sub.startswith("  ") and not sst.startswith("- ") and ":" in sst:
                            sk, sv = sst.split(":", 1)
                            obj[sk.strip()] = _unquote(sv)
                            i += 1
                        else:
                            break
                    items.append(obj)
                else:
                    items.append(_unquote(item_content))
                    i += 1
            elif nxt.startswith(" ") or nxt.startswith("\t"):
                raise ValueError(f"{source_name}: malformed list entry under '{key}': {nxt!r}")
            else:
                break
        data[key] = items

    return data, body


def _inline_md(text: str) -> str:
    """Safely render inline Markdown (code, links, bold, italic) on escaped text."""
    code_tokens: list[str] = []

    def save_code(match: re.Match[str]) -> str:
        idx = len(code_tokens)
        code_tokens.append(f"<code>{html.escape(match.group(1))}</code>")
        return f"\x00CODE{idx}\x00"

    work = re.sub(r"`([^`]+)`", save_code, text)

    link_tokens: list[str] = []

    def save_link(match: re.Match[str]) -> str:
        label = html.escape(match.group(1))
        url = match.group(2).strip()
        if url.startswith("http://") or url.startswith("https://"):
            safe_url = html.escape(url, quote=True)
            idx = len(link_tokens)
            link_tokens.append(f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer">{label}</a>')
            return f"\x00LINK{idx}\x00"
        return label

    work = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", save_link, work)
    work = html.escape(work)
    work = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", work)
    work = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", work)

    for idx, tok in enumerate(link_tokens):
        work = work.replace(f"\x00LINK{idx}\x00", tok)
    for idx, tok in enumerate(code_tokens):
        work = work.replace(f"\x00CODE{idx}\x00", tok)
    return work


def _split_table_row(line: str) -> list[str]:
    row = line.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    return [cell.strip() for cell in row.split("|")]


def render_markdown(md: str) -> str:
    """Convert Markdown (headings, lists, blockquotes, fenced code, tables) to safe HTML."""
    lines = md.splitlines()
    out: list[str] = []
    i = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code blocks
        if stripped.startswith("```"):
            i += 1
            code_lines: list[str] = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < len(lines) and lines[i].strip().startswith("```"):
                i += 1
            out.append(f'<pre class="code-block"><code>{html.escape(chr(10).join(code_lines))}</code></pre>')
            continue

        if stripped.startswith("### "):
            out.append(f"<h3>{_inline_md(stripped[4:].strip())}</h3>")
            i += 1
            continue

        if stripped.startswith("## "):
            out.append(f"<h2>{_inline_md(stripped[3:].strip())}</h2>")
            i += 1
            continue

        # Markdown pipe table
        if (
            "|" in stripped
            and i + 1 < len(lines)
            and "|" in lines[i + 1]
            and TABLE_SEP_RE.match(lines[i + 1].strip())
        ):
            headers = _split_table_row(stripped)
            i += 2
            body_rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip() and "|" in lines[i].strip():
                body_rows.append(_split_table_row(lines[i]))
                i += 1
            thead = "<tr>" + "".join(f"<th>{_inline_md(h)}</th>" for h in headers) + "</tr>"
            tbody_parts = []
            for r in body_rows:
                padded = r + [""] * max(0, len(headers) - len(r))
                cells = "".join(f"<td>{_inline_md(c)}</td>" for c in padded[: len(headers)])
                tbody_parts.append(f"<tr>{cells}</tr>")
            out.append(
                f'<div class="table-wrap"><table class="data-table"><thead>{thead}</thead>'
                f'<tbody>{"".join(tbody_parts)}</tbody></table></div>'
            )
            continue

        if stripped.startswith("> "):
            quote_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("> "):
                quote_lines.append(lines[i].strip()[2:].strip())
                i += 1
            out.append(f"<blockquote><p>{_inline_md(' '.join(quote_lines))}</p></blockquote>")
            continue

        if stripped.startswith("- ") or stripped.startswith("* "):
            items: list[str] = []
            while i < len(lines) and (lines[i].strip().startswith("- ") or lines[i].strip().startswith("* ")):
                items.append(f"<li>{_inline_md(lines[i].strip()[2:].strip())}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                content = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                items.append(f"<li>{_inline_md(content)}</li>")
                i += 1
            out.append("<ol>" + "".join(items) + "</ol>")
            continue

        para_lines: list[str] = []
        while i < len(lines):
            cur = lines[i].strip()
            if (
                not cur
                or cur.startswith("```")
                or cur.startswith("## ")
                or cur.startswith("### ")
                or cur.startswith("> ")
                or cur.startswith("- ")
                or cur.startswith("* ")
                or re.match(r"^\d+\.\s+", cur)
                or (
                    "|" in cur
                    and i + 1 < len(lines)
                    and "|" in lines[i + 1]
                    and TABLE_SEP_RE.match(lines[i + 1].strip())
                )
            ):
                break
            para_lines.append(cur)
            i += 1
        out.append(f"<p>{_inline_md(' '.join(para_lines))}</p>")

    return "\n".join(out)


def validate_entry(meta: dict[str, Any], body: str, source_name: str, seen_ids: set[str]) -> list[str]:
    """Validate one parsed entry and return a list of error strings."""
    errors: list[str] = []
    for key in REQUIRED_KEYS:
        if key not in meta:
            errors.append(f"{source_name}: missing required key '{key}'")

    if errors:
        return errors

    eid = str(meta["id"]).strip()
    if not eid:
        errors.append(f"{source_name}: empty 'id'")
    elif eid in seen_ids:
        errors.append(f"{source_name}: duplicate id '{eid}'")
    else:
        seen_ids.add(eid)

    if not str(meta["title"]).strip():
        errors.append(f"{source_name}: empty 'title'")

    date_str = str(meta["date"]).strip()
    if not DATE_RE.match(date_str):
        errors.append(f"{source_name}: date '{date_str}' must match YYYY-MM-DD")
    else:
        try:
            dt.date.fromisoformat(date_str)
        except ValueError:
            errors.append(f"{source_name}: invalid calendar date '{date_str}'")

    status = str(meta["status"]).strip()
    if status not in VALID_STATUSES:
        errors.append(f"{source_name}: invalid status '{status}' (expected one of {VALID_STATUSES})")

    for list_key in ("archives", "shelfmarks", "links"):
        if not isinstance(meta[list_key], list):
            errors.append(f"{source_name}: '{list_key}' must be a YAML list")

    for opt_key in ("updates", "supersedes"):
        if opt_key in meta and not isinstance(meta[opt_key], list):
            errors.append(f"{source_name}: '{opt_key}' must be a YAML list")

    valid_http_links = 0
    if isinstance(meta["links"], list):
        for idx, lk in enumerate(meta["links"]):
            if not isinstance(lk, dict) or not str(lk.get("label", "")).strip() or not str(lk.get("url", "")).strip():
                errors.append(f"{source_name}: links[{idx}] must have non-empty 'label' and 'url'")
            else:
                url = str(lk["url"]).strip()
                if not (url.startswith("http://") or url.startswith("https://")):
                    errors.append(f"{source_name}: links[{idx}] url must start with http:// or https://")
                else:
                    valid_http_links += 1

    if status in ("verified", "metadata_fix") and valid_http_links == 0:
        errors.append(f"{source_name}: status '{status}' requires at least one http(s):// link")

    combined_text = json.dumps(meta, ensure_ascii=False) + "\n" + body
    if TODO_RE.search(combined_text):
        errors.append(f"{source_name}: contains unresolved TODO/TBD placeholder")

    for pat in FORBIDDEN_LOCAL_PATTERNS:
        if pat in combined_text:
            errors.append(f"{source_name}: contains forbidden local path reference '{pat}'")

    if not body.strip():
        errors.append(f"{source_name}: empty Markdown body")

    return errors


def validate_cross_references(entries: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    by_id = {e["id"]: e for e in entries}
    for e in entries:
        for rel_key in ("updates", "supersedes"):
            for target_id in e.get(rel_key, []):
                if target_id == e["id"]:
                    errors.append(f"{e['file']}: '{rel_key}' cannot reference itself ({target_id})")
                elif target_id not in by_id:
                    errors.append(f"{e['file']}: '{rel_key}' references unknown entry id '{target_id}'")
    return errors


def resolve_relations(entries: list[dict[str, Any]]) -> None:
    by_id = {e["id"]: e for e in entries}

    def ref_summary(item: dict[str, Any]) -> dict[str, str]:
        return {
            "id": item["id"],
            "title": item["title"],
            "date": item["date"],
            "status": item["status"],
            "status_label": item["status_label"],
            "url": item["url"],
        }

    for e in entries:
        e["updated_by"] = []
        e["superseded_by"] = []
        e["updates_entries"] = [ref_summary(by_id[t]) for t in e.get("updates", []) if t in by_id]
        e["supersedes_entries"] = [ref_summary(by_id[t]) for t in e.get("supersedes", []) if t in by_id]

    for e in entries:
        for t in e.get("updates", []):
            if t in by_id:
                by_id[t]["updated_by"].append(ref_summary(e))
        for t in e.get("supersedes", []):
            if t in by_id:
                by_id[t]["superseded_by"].append(ref_summary(e))


def validate_archives(archives_data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    sources = archives_data.get("sources")
    if not isinstance(sources, list) or not sources:
        return ["archives/sources.json: 'sources' must be a non-empty list"]
    seen_ids: set[str] = set()
    for idx, src in enumerate(sources):
        for k in ("id", "name", "access_status", "url", "checked_scope", "notes"):
            if not str(src.get(k, "")).strip():
                errors.append(f"archives/sources.json[{idx}]: missing or empty '{k}'")
        sid = str(src.get("id", "")).strip()
        if sid in seen_ids:
            errors.append(f"archives/sources.json[{idx}]: duplicate id '{sid}'")
        seen_ids.add(sid)
        if src.get("access_status") not in VALID_ARCHIVE_ACCESS:
            errors.append(f"archives/sources.json[{idx}]: invalid access_status '{src.get('access_status')}'")
    return errors


def _relation_callout_html(entry: dict[str, Any]) -> str:
    blocks: list[str] = []
    if entry.get("superseded_by"):
        items = "".join(
            f'<li><a href="{html.escape(r["url"], quote=True)}">{html.escape(r["id"])}: {html.escape(r["title"])}</a> ({html.escape(r["date"])})</li>'
            for r in entry["superseded_by"]
        )
        blocks.append(f'<div class="relation-box relation-alert"><h3>Superseded by newer note</h3><ul>{items}</ul></div>')
    if entry.get("updated_by"):
        items = "".join(
            f'<li><a href="{html.escape(r["url"], quote=True)}">{html.escape(r["id"])}: {html.escape(r["title"])}</a> ({html.escape(r["date"])})</li>'
            for r in entry["updated_by"]
        )
        blocks.append(f'<div class="relation-box relation-update"><h3>Updated by newer note</h3><ul>{items}</ul></div>')
    if entry.get("updates_entries"):
        items = "".join(
            f'<li><a href="{html.escape(r["url"], quote=True)}">{html.escape(r["id"])}: {html.escape(r["title"])}</a> ({html.escape(r["date"])})</li>'
            for r in entry["updates_entries"]
        )
        blocks.append(f'<div class="relation-box relation-context"><h3>Updates earlier note</h3><ul>{items}</ul></div>')
    if entry.get("supersedes_entries"):
        items = "".join(
            f'<li><a href="{html.escape(r["url"], quote=True)}">{html.escape(r["id"])}: {html.escape(r["title"])}</a> ({html.escape(r["date"])})</li>'
            for r in entry["supersedes_entries"]
        )
        blocks.append(f'<div class="relation-box relation-context"><h3>Supersedes earlier note</h3><ul>{items}</ul></div>')
    return "\n".join(blocks)


def render_entry_page(entry: dict[str, Any], built_date: str) -> str:
    title_esc = html.escape(entry["title"])
    summary_esc = html.escape(entry["summary"], quote=True)
    eid_esc = html.escape(entry["id"])
    status_cls = html.escape(entry["status"])
    status_lbl = html.escape(entry["status_label"])
    archives_str = html.escape(", ".join(entry["archives"]))
    region_esc = html.escape(entry["region"])
    agent_esc = html.escape(entry["agent"])
    date_esc = html.escape(entry["date"])
    file_esc = html.escape(entry["file"])
    relations_html = _relation_callout_html(entry)

    caveats_html = ""
    if entry.get("caveats"):
        caveats_html = (
            '<div class="sheet-caveats"><h3>Caveats and open checks</h3>'
            f'<p>{html.escape(entry["caveats"])}</p></div>'
        )

    shelfmarks_html = "".join(f"<li><code>{html.escape(s)}</code></li>" for s in entry["shelfmarks"])
    links_html = "".join(
        f'<li><a href="{html.escape(lk["url"], quote=True)}" target="_blank" rel="noopener noreferrer">'
        f'{html.escape(lk["label"])}</a></li>'
        for lk in entry["links"]
    )
    primary_cite = (
        f'Open Archival Ledger, note {eid_esc} ({date_esc}): "{title_esc}". '
        f"Logged with assistance from {agent_esc}. License: CC0 1.0 Public Domain."
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title_esc} | Open Archival Ledger</title>
  <meta name="description" content="{summary_esc}" />
  <meta property="og:type" content="article" />
  <meta property="og:title" content="{title_esc}" />
  <meta property="og:description" content="{summary_esc}" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Newsreader:opsz,wght@6..72,500;6..72,600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/styles.css" />
  <script>
    window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};
  </script>
  <script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <a href="/#ledger" class="brand">Open Archival Ledger</a>
      <nav class="site-nav" aria-label="Primary navigation">
        <a href="/#ledger" class="nav-link">Ledger</a>
        <a href="/#dead-ends" class="nav-link">Dead ends</a>
        <a href="/#archives" class="nav-link">Archive register</a>
        <a href="/#append" class="nav-link">How to append</a>
      </nav>
    </div>
  </header>

  <main class="page-shell">
    <article class="entry-page">
      <div class="entry-page-bar">
        <a href="/#ledger" class="back-link">Back to ledger</a>
        <button type="button" class="sheet-close print-hide" onclick="window.print()">Print or save PDF</button>
      </div>

      <p class="sheet-status status-text-{status_cls}">{status_lbl} ({eid_esc})</p>
      <h1 class="entry-page-title">{title_esc}</h1>
      <p class="sheet-meta-line">{date_esc} | Region: {region_esc} | Logged by: {agent_esc} | Archives: {archives_str}</p>
      <p class="sheet-summary">{html.escape(entry["summary"])}</p>

      {relations_html}
      {caveats_html}

      <div class="sheet-prose">
        {entry["body_html"]}
      </div>

      <div class="sheet-section">
        <h2>Shelfmarks and identifiers</h2>
        <ul class="plain-list">{shelfmarks_html}</ul>
      </div>

      <div class="sheet-section">
        <h2>Direct primary links</h2>
        <ul class="plain-list">{links_html}</ul>
      </div>

      <div class="sheet-section verify-box">
        <h2>How to verify or reuse</h2>
        <p>Notes in this ledger are AI-assisted and human-curated. Never cite this page as an authority: click the direct primary links above and verify the original manuscript scan, catalogue record, or printed page yourself. All notes are dedicated to the public domain (CC0 1.0).</p>
        <p class="cite-text">{primary_cite}</p>
        <p class="sheet-file">Source file: <code>{file_esc}</code></p>
      </div>
    </article>
  </main>

  <footer class="site-footer">
    <div class="footer-inner">
      <p>Notes and data: CC0 1.0 Public Domain. Code: MIT License.</p>
      <p class="footer-links">
        <a href="/data/ledger.json" target="_blank" rel="noopener noreferrer">ledger.json</a>
        <a href="/llms.txt" target="_blank" rel="noopener noreferrer">llms.txt</a>
        <a href="/sitemap.xml" target="_blank" rel="noopener noreferrer">sitemap.xml</a>
        <span>Updated {built_date}</span>
      </p>
    </div>
  </footer>
</body>
</html>
"""


def write_entry_pages(root: Path, entries: list[dict[str, Any]], built_date: str) -> None:
    entry_dir = root / "public" / "entry"
    entry_dir.mkdir(parents=True, exist_ok=True)
    expected_files = set()
    for e in entries:
        fn = f"{e['id']}.html"
        expected_files.add(fn)
        (entry_dir / fn).write_text(render_entry_page(e, built_date), encoding="utf-8")
    for stale in entry_dir.glob("*.html"):
        if stale.name not in expected_files:
            stale.unlink()


def generate_sitemap(entries: list[dict[str, Any]], site_url: str, built_date: str) -> str:
    urls = [f"  <url><loc>{html.escape(site_url)}/</loc><lastmod>{built_date}</lastmod></url>"]
    for e in entries:
        urls.append(
            f"  <url><loc>{html.escape(site_url)}{html.escape(e['url'])}</loc>"
            f"<lastmod>{html.escape(e['date'])}</lastmod></url>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def generate_robots_txt(site_url: str) -> str:
    return f"User-agent: *\nAllow: /\nSitemap: {site_url}/sitemap.xml\n"


def generate_llms_txt(entries: list[dict[str, Any]], archives: list[dict[str, Any]], built_at: str) -> str:
    lines: list[str] = [
        "# Open Archival Ledger",
        "",
        "Public-domain (CC0 1.0) appendable research notebook tracking Kerala, Indian Ocean, and Vatican",
        "archival work. Read this file first before running new queries so you do not repeat verified",
        "negative checks, debunked claims, updated open leads, or requests to blocked hosts.",
        "",
        f"Last built: {built_at}",
        f"Total entries: {len(entries)}",
        "",
    ]

    # Call out open leads already updated/answered so fresh agents skip redundant sweeps
    active_leads = [e for e in entries if e["status"] == "open_lead" and not e["updated_by"] and not e["superseded_by"]]
    updated_leads = [e for e in entries if e["status"] == "open_lead" and (e["updated_by"] or e["superseded_by"])]

    for st in VALID_STATUSES:
        if st == "open_lead":
            sections = [
                ("Active open leads (not yet updated)", active_leads),
                ("Open leads already updated by newer notes (read the newer note first)", updated_leads),
            ]
        else:
            sections = [(STATUS_LABELS[st], [e for e in entries if e["status"] == st])]

        for heading, group in sections:
            if not group:
                continue
            lines.append(f"## {heading} ({len(group)})")
            lines.append("")
            for e in group:
                sm = ", ".join(e["shelfmarks"]) if e["shelfmarks"] else "none"
                lines.append(f"- [{e['id']}] {e['title']} ({e['date']}, agent: {e['agent']})")
                lines.append(f"  Page: {e['url']}")
                lines.append(f"  Shelfmarks: {sm}")
                lines.append(f"  Summary: {e['summary']}")
                if e.get("updates"):
                    lines.append(f"  Updates: {', '.join(e['updates'])}")
                if e.get("supersedes"):
                    lines.append(f"  Supersedes: {', '.join(e['supersedes'])}")
                if e.get("updated_by"):
                    lines.append(f"  Updated by: {', '.join(r['id'] for r in e['updated_by'])}")
                if e.get("superseded_by"):
                    lines.append(f"  Superseded by: {', '.join(r['id'] for r in e['superseded_by'])}")
                if e.get("caveats"):
                    lines.append(f"  Caveats: {e['caveats']}")
                for lk in e["links"]:
                    lines.append(f"  Link: {lk['label']} -> {lk['url']}")
                lines.append("")

    lines.append("## Archive Access Register")
    lines.append("")
    for src in archives:
        lines.append(f"- [{src['access_status']}] {src['name']}: {src['url']}")
        lines.append(f"  Checked: {src['checked_scope']}")
        lines.append(f"  Notes: {src['notes']}")
    lines.append("")
    return "\n".join(lines)


def build_ledger(root_dir: Path | None = None) -> dict[str, Any]:
    root = root_dir or Path(__file__).resolve().parent.parent
    entries_dir = root / "entries"
    archives_path = root / "archives" / "sources.json"
    out_data_dir = root / "public" / "data"
    out_data_dir.mkdir(parents=True, exist_ok=True)
    site_url = os.environ.get("SITE_URL", "https://open-archival-ledger.vercel.app").rstrip("/")

    entry_files = sorted(
        p for p in entries_dir.glob("*.md") if p.is_file() and not p.name.startswith("_")
    )
    if not entry_files:
        raise ValueError("No entry Markdown files found in entries/")

    errors: list[str] = []
    seen_ids: set[str] = set()
    entries: list[dict[str, Any]] = []

    for path in entry_files:
        raw = path.read_text(encoding="utf-8")
        try:
            meta, body = parse_frontmatter(raw, path.name)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        errs = validate_entry(meta, body, path.name, seen_ids)
        if errs:
            errors.extend(errs)
            continue
        eid = str(meta["id"]).strip()
        entries.append(
            {
                "id": eid,
                "url": f"/entry/{eid}.html",
                "slug": path.stem,
                "file": f"entries/{path.name}",
                "title": str(meta["title"]).strip(),
                "date": str(meta["date"]).strip(),
                "status": str(meta["status"]).strip(),
                "status_label": STATUS_LABELS[str(meta["status"]).strip()],
                "region": str(meta["region"]).strip(),
                "archives": [str(a).strip() for a in meta["archives"]],
                "shelfmarks": [str(s).strip() for s in meta["shelfmarks"]],
                "agent": str(meta["agent"]).strip(),
                "updates": [str(x).strip() for x in meta.get("updates", []) if str(x).strip()],
                "supersedes": [str(x).strip() for x in meta.get("supersedes", []) if str(x).strip()],
                "summary": str(meta["summary"]).strip(),
                "caveats": str(meta.get("caveats", "")).strip(),
                "links": [{"label": str(lk["label"]).strip(), "url": str(lk["url"]).strip()} for lk in meta["links"]],
                "body_markdown": body,
                "body_html": render_markdown(body),
            }
        )

    errors.extend(validate_cross_references(entries))

    archives_json = json.loads(archives_path.read_text(encoding="utf-8"))
    errors.extend(validate_archives(archives_json))

    if errors:
        raise ValueError("Ledger validation failed:\n  - " + "\n  - ".join(errors))

    resolve_relations(entries)

    status_rank = {s: i for i, s in enumerate(VALID_STATUSES)}
    entries.sort(key=lambda e: (e["date"], -status_rank[e["status"]], e["id"]), reverse=True)

    counts = {s: sum(1 for e in entries if e["status"] == s) for s in VALID_STATUSES}
    counts["total"] = len(entries)

    all_archives = sorted({a for e in entries for a in e["archives"]})
    all_agents = sorted({e["agent"] for e in entries})
    all_regions = sorted({e["region"] for e in entries})
    now_utc = dt.datetime.now(dt.timezone.utc)
    built_at = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    built_date = now_utc.strftime("%Y-%m-%d")

    payload = {
        "name": "Open Archival Ledger",
        "license": "CC0-1.0 (notes and data), MIT (code)",
        "built_at": built_at,
        "counts": counts,
        "archive_facets": all_archives,
        "agent_facets": all_agents,
        "region_facets": all_regions,
        "entries": entries,
        "sources": archives_json["sources"],
    }

    (out_data_dir / "ledger.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (root / "public" / "llms.txt").write_text(
        generate_llms_txt(entries, archives_json["sources"], built_at), encoding="utf-8"
    )
    write_entry_pages(root, entries, built_date)
    (root / "public" / "sitemap.xml").write_text(
        generate_sitemap(entries, site_url, built_date), encoding="utf-8"
    )
    (root / "public" / "robots.txt").write_text(
        generate_robots_txt(site_url), encoding="utf-8"
    )
    return payload


def main() -> int:
    try:
        payload = build_ledger()
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    c = payload["counts"]
    print(
        f"Built Open Archival Ledger: {c['total']} entries "
        f"(verified={c['verified']}, metadata_fix={c['metadata_fix']}, "
        f"open_lead={c['open_lead']}, negative_result={c['negative_result']}, "
        f"debunked={c['debunked']}), {len(payload['sources'])} archive sources, "
        f"{c['total']} static entry pages."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
