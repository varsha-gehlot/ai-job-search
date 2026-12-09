"""tools/listing_links.py pulls posting links out of a saved listing page."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TOOL = REPO / "tools" / "listing_links.py"

PAGE = """<html><head><script>var a='<a href="/job/evil">x</a>';</script></head><body>
<h2><a href="https://lawbhoomi.com/legal-associate-at-acme/">Legal Associate at Acme [PQE 0-2 Yrs]: Apply Now!</a></h2>
<a href="/legal-associate-at-acme/#comments">2</a>
<a href="/category/job-updates/">Jobs</a>
<a href="https://evil.example/legal-associate-at-acme/">Off-site copy</a>
<a href="javascript:alert(1)">bad</a>
<h2><a href="/internship-at-beta-legal/">Internship at <b>Beta</b> &amp; Co</a></h2>
</body></html>"""


def run(page: Path, *args):
    return subprocess.run(
        [sys.executable, str(TOOL), str(page), *args], capture_output=True, text=True, encoding="utf-8"
    )


class ListingLinks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.page = Path(tmp.name) / "page.html"
        self.page.write_text(PAGE, encoding="utf-8")

    def test_extracts_same_host_matches_with_clean_titles(self):
        result = run(self.page, "--base", "https://lawbhoomi.com/category/job-updates/", "--match", r"lawbhoomi\.com/(?!category/)[a-z0-9-]+/$")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            [
                {"title": "Legal Associate at Acme [PQE 0-2 Yrs]: Apply Now!", "url": "https://lawbhoomi.com/legal-associate-at-acme/"},
                {"title": "Internship at Beta & Co", "url": "https://lawbhoomi.com/internship-at-beta-legal/"},
            ],
        )

    def test_title_filter_drops_navigation_links(self):
        result = run(self.page, "--base", "https://lawbhoomi.com/", "--match", "lawbhoomi", "--title", "apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([link["url"] for link in json.loads(result.stdout)], ["https://lawbhoomi.com/legal-associate-at-acme/"])

    def test_refuses_files_outside_temp(self):
        result = run(REPO / "CLAUDE.md", "--base", "https://lawbhoomi.com/", "--match", ".")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")

    def test_embedded_jobs_reads_next_data(self):
        record = {
            "applicationUrl": None, "company": {"slug": "acme-corp", "name": "xY9q"},
            "employmentTypes": ["FULL_TIME"], "experienceLevel": "0-2", "id": "2508040293",
            "locations": ["Bangalore, Karnataka, India"], "published": "2026-12-08T12:54:18",
            "title": "Executive,  Group Compliance", "workArrangement": "On-site",
        }
        payload = '0:["x"]\n5:' + json.dumps({"jobs": [record, record]})
        chunk = json.dumps(payload)[1:-1]
        self.page.write_text(f'<script>self.__next_f.push([1,"{chunk}"])</script>', encoding="utf-8")
        base = "https://www.careerhound.io/job-search/all?categories=legal&countries=IN"
        result = run(self.page, "--base", base, "--embedded-jobs")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [{
            "title": "Executive, Group Compliance", "url": base + "#job-2508040293", "company": "acme-corp",
            "locations": ["Bangalore, Karnataka, India"], "published": "2026-12-08T12:54:18",
            "experience": "0-2", "work_mode": "On-site", "employment_types": ["FULL_TIME"],
        }])

    def test_match_required_without_embedded_jobs(self):
        result = run(self.page, "--base", "https://lawbhoomi.com/")
        self.assertNotEqual(result.returncode, 0)

    def test_rejects_non_http_base(self):
        result = run(self.page, "--base", "file:///etc/passwd", "--match", ".")
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
