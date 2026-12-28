import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build  # noqa: E402


class TestOpenArchivalLedger(unittest.TestCase):
    def test_build_outputs_and_counts(self):
        payload = build.build_ledger(ROOT)
        ledger_path = ROOT / "public" / "data" / "ledger.json"
        llms_path = ROOT / "public" / "llms.txt"
        self.assertTrue(ledger_path.exists())
        self.assertTrue(llms_path.exists())

        loaded = json.loads(ledger_path.read_text(encoding="utf-8"))
        n_files = len([p for p in (ROOT / "entries").glob("*.md") if not p.name.startswith("_")])
        self.assertGreaterEqual(n_files, 15)
        self.assertEqual(loaded["counts"]["total"], n_files)
        self.assertEqual(len(loaded["entries"]), n_files)
        self.assertGreaterEqual(len(loaded["sources"]), 15)
        self.assertGreaterEqual(loaded["counts"]["verified"], 3)
        self.assertGreaterEqual(loaded["counts"]["metadata_fix"], 4)
        self.assertGreaterEqual(loaded["counts"]["open_lead"], 4)
        self.assertGreaterEqual(loaded["counts"]["negative_result"], 2)
        self.assertGreaterEqual(loaded["counts"]["debunked"], 2)

        llms = llms_path.read_text(encoding="utf-8")
        self.assertIn("ADJ-REL-01", llms)
        self.assertIn("ADJ-HEB-01", llms)
        self.assertIn("ADJ-PAO-03", llms)
        self.assertIn("blocked_waf", llms)
        self.assertIn("digitale-sammlungen.de", llms)
        self.assertEqual(payload["counts"]["total"], n_files)

    def test_validator_rejects_todo_and_missing_links(self):
        bad_meta = {
            "id": "BAD-01",
            "title": "Unfinished entry",
            "date": "2026-12-28",
            "status": "verified",
            "region": "Kerala",
            "archives": ["DigiVatLib"],
            "shelfmarks": ["Vat.ind.7"],
            "agent": "codex",
            "summary": "TODO finish reading folio.",
            "links": [],
        }
        errs = build.validate_entry(bad_meta, "Body text here.", "bad.md", set())
        joined = "\n".join(errs)
        self.assertIn("TODO", joined)
        self.assertIn("requires at least one http(s):// link", joined)

    def test_validator_rejects_duplicate_ids_and_bad_status(self):
        meta = {
            "id": "DUP-01",
            "title": "Duplicate",
            "date": "2026-13-40",
            "status": "amazing_breakthrough",
            "region": "Kerala",
            "archives": ["DigiVatLib"],
            "shelfmarks": ["Borg.ind.10"],
            "agent": "claude",
            "summary": "Test summary.",
            "links": [{"label": "X", "url": "https://digi.vatlib.it/"}],
        }
        errs = build.validate_entry(meta, "Body", "dup.md", {"DUP-01"})
        joined = "\n".join(errs)
        self.assertIn("duplicate id", joined)
        self.assertIn("invalid calendar date", joined)
        self.assertIn("invalid status", joined)

    def test_ui_copy_has_no_em_dashes_or_spaced_en_dashes(self):
        for fn in ("index.html", "app.js", "styles.css"):
            txt = (ROOT / "public" / fn).read_text(encoding="utf-8")
            self.assertNotIn("—", txt, f"Found em-dash in public/{fn}")
            self.assertNotIn(" – ", txt, f"Found spaced en-dash in public/{fn}")
            self.assertNotIn("transition: all", txt, f"Found transition: all in public/{fn}")

    def test_js_syntax_and_vercel_config(self):
        res = subprocess.run(["node", "--check", str(ROOT / "public" / "app.js")], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        vc = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
        self.assertEqual(vc.get("outputDirectory"), "public")
        self.assertTrue(vc.get("cleanUrls"))

    def test_blocked_hosts_documented_in_sources_and_playbooks(self):
        sources = json.loads((ROOT / "archives" / "sources.json").read_text(encoding="utf-8"))["sources"]
        blocked_urls = [s["url"] for s in sources if s["access_status"] == "blocked_waf"]
        self.assertTrue(any("digitale-sammlungen.de" in u for u in blocked_urls))
        self.assertTrue(any("oapen.org" in u for u in blocked_urls))
        self.assertTrue((ROOT / "AGENTS.md").exists())
        self.assertTrue((ROOT / "CLAUDE.md").exists())

    def test_no_local_path_leaks_in_public_outputs(self):
        for fn in ("data/ledger.json", "llms.txt", "sitemap.xml"):
            txt = (ROOT / "public" / fn).read_text(encoding="utf-8")
            for forbidden in ("/Users/", "data/raw/", "data/discovery/", "kerala-archive-gazetteer", "file://", "OAL-DEBUNK-01"):
                self.assertNotIn(forbidden, txt, f"Found {forbidden!r} in public/{fn}")

    def test_bidirectional_updates_and_dangling_ref_rejection(self):
        loaded = json.loads((ROOT / "public" / "data" / "ledger.json").read_text(encoding="utf-8"))
        by_id = {e["id"]: e for e in loaded["entries"]}
        self.assertIn("OAL-20261228-05", [r["id"] for r in by_id["ADJ-HEB-01"]["updated_by"]])
        self.assertIn("OAL-20261228-08", [r["id"] for r in by_id["OAL-LEAD-01"]["updated_by"]])
        self.assertIn("OAL-20261228-01", [r["id"] for r in by_id["ADJ-VOC-01"]["updated_by"]])

        errs = build.validate_cross_references(
            [{"id": "A", "file": "a.md", "updates": ["DOES-NOT-EXIST"], "supersedes": []}]
        )
        self.assertTrue(errs and "unknown entry id" in errs[0])

    def test_validator_rejects_local_workspace_paths(self):
        meta = {
            "id": "LEAK-01",
            "title": "Leak check",
            "date": "2026-12-28",
            "status": "open_lead",
            "region": "Kerala",
            "archives": ["DigiVatLib"],
            "shelfmarks": ["Vat.ind.7"],
            "agent": "codex",
            "summary": "See kerala-archive-gazetteer data/discovery/foo.",
            "links": [{"label": "X", "url": "https://digi.vatlib.it/"}],
        }
        errs = build.validate_entry(meta, "Body text.", "leak.md", set())
        joined = "\n".join(errs)
        self.assertIn("kerala-archive-gazetteer", joined)
        self.assertIn("data/discovery/", joined)

    def test_markdown_table_and_fenced_code_rendering(self):
        md = (
            "| Col A | Col B |\n"
            "| --- | --- |\n"
            "| `1` | **two** |\n\n"
            "```text\n"
            "line 1\n"
            "line 2\n"
            "```"
        )
        rendered = build.render_markdown(md)
        self.assertIn('<table class="data-table">', rendered)
        self.assertIn("<th>Col A</th>", rendered)
        self.assertIn("<td><code>1</code></td>", rendered)
        self.assertIn('<pre class="code-block"><code>line 1\nline 2</code></pre>', rendered)

    def test_static_pages_sitemap_robots_and_license(self):
        self.assertTrue((ROOT / "LICENSE").exists())
        lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("CC0 1.0", lic)
        self.assertIn("MIT License", lic)
        self.assertTrue((ROOT / "public" / "sitemap.xml").exists())
        self.assertTrue((ROOT / "public" / "robots.txt").exists())
        for eid in ("ADJ-REL-01", "ADJ-HEB-01", "OAL-20261228-05"):
            p = ROOT / "public" / "entry" / f"{eid}.html"
            self.assertTrue(p.exists(), f"Missing {p}")
            html_txt = p.read_text(encoding="utf-8")
            self.assertNotIn("—", html_txt)
            self.assertIn("CC0 1.0 Public Domain", html_txt)
        heb_html = (ROOT / "public" / "entry" / "ADJ-HEB-01.html").read_text(encoding="utf-8")
        self.assertIn("Updated by newer note", heb_html)
        self.assertIn("OAL-20261228-05", heb_html)

    def test_cloud_routine_files_and_preflight_script(self):
        for rel in ("prompts/sprint.md", "prompts/synthesis.md", "scripts/routine_check.py", ".github/workflows/validate.yml"):
            self.assertTrue((ROOT / rel).exists(), f"Missing {rel}")
        res = subprocess.run([sys.executable, str(ROOT / "scripts" / "routine_check.py")], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        report = json.loads(res.stdout)
        self.assertIn("synthesis_due", report)
        self.assertIn("active_open_leads", report)
        self.assertIn("blocked_waf_hosts", report)
        self.assertGreaterEqual(report["total_entries"], 24)


if __name__ == "__main__":
    unittest.main()
