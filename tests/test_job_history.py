"""tools/job_history.py turns seen_jobs.json into a readable history.

The values it writes come from scraped postings (untrusted), so the tests pin
the two escapes that matter: a CSV cell a spreadsheet would run as a formula,
and a Markdown cell that could break the table or inject a link.
"""
import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

REPO = Path(__file__).resolve().parent.parent
TOOL = REPO / "tools" / "job_history.py"


def entry(**fields):
    base = {
        "title": "Legal Associate",
        "company": "Acme Legal",
        "url": "https://www.lawctopus.com/job-post-legal-associate-acme/",
        "first_seen": "2026-12-09",
        "posted_date": "2026-12-08",
        "deadline": None,
        "fit": "high",
        "status": "new",
        "portal": "lawctopus.com",
        "source": "websearch",
    }
    base.update(fields)
    return base


class JobHistoryTool(unittest.TestCase):
    def run_tool(self, seen, day="2026-12-09"):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        state = Path(tmp.name) / "seen_jobs.json"
        state.write_text(json.dumps({"seen": seen}), encoding="utf-8")
        out = Path(tmp.name) / "history"
        result = subprocess.run(
            [sys.executable, str(TOOL), "--date", day, "--state", str(state), "--out", str(out)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return out, json.loads(result.stdout)

    def test_digest_lists_kept_jobs_best_fit_first_and_filtered_separately(self):
        out, summary = self.run_tool(
            {
                "a": entry(title="Contract Analyst", fit="low"),
                "b": entry(title="Corporate Associate", fit="high", role_type="job", flags=["exp. not stated"]),
                "c": entry(title="Litigation Associate", status="skipped", skip_reason="litigation"),
                "d": entry(title="Old Job", first_seen="2026-12-01"),
            }
        )
        self.assertEqual(summary["kept_today"], 2)
        self.assertEqual(summary["filtered_today"], 1)
        digest = (out / "2026-12-09.md").read_text(encoding="utf-8")
        self.assertLess(digest.index("Corporate Associate"), digest.index("Contract Analyst"))
        self.assertIn("⚠ exp. not stated", digest)
        self.assertIn("## Filtered out", digest)
        self.assertIn("litigation", digest)
        self.assertNotIn("Old Job", digest)

    def test_index_has_one_row_per_day(self):
        out, _ = self.run_tool({"a": entry(), "b": entry(title="Intern", first_seen="2026-12-08", role_type="internship")})
        index = (out / "index.md").read_text(encoding="utf-8")
        self.assertIn("| 2026-12-09 | 1 |", index)
        self.assertIn("| 2026-12-08 | 1 | 1 | 0 | 0 | 1 |", index)

    def test_csv_neutralises_formulas(self):
        out, _ = self.run_tool({"a": entry(title='=HYPERLINK("http://evil.example","x")', company="+Acme")})
        with (out / "all_jobs.csv").open(encoding="utf-8-sig", newline="") as fh:
            row = next(csv.DictReader(fh))
        self.assertTrue(row["title"].startswith("'="))
        self.assertTrue(row["company"].startswith("'+"))

    def test_markdown_cells_cannot_break_the_table_or_add_links(self):
        out, _ = self.run_tool({"a": entry(title="A | B [click](http://evil.example)", url="javascript:alert(1)")})
        digest = (out / "2026-12-09.md").read_text(encoding="utf-8")
        row = next(line for line in digest.splitlines() if line.startswith("| 1 |"))
        self.assertIn("A \\| B \\[click\\]", row)
        self.assertNotIn("](javascript", row)
        self.assertNotIn("[Link](javascript", row)

    def test_missing_state_writes_an_empty_history(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = Path(tmp.name) / "history"
        result = subprocess.run(
            [sys.executable, str(TOOL), "--date", "2026-12-09", "--state", str(Path(tmp.name) / "none.json"), "--out", str(out)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No new postings", (out / "2026-12-09.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
