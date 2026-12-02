import contextlib
import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from collect_greenhouse import collect


BOARDS = {"one": "One", "two": "Two"}


def posting(post_id, title, location):
    return {
        "id": post_id, "title": title, "location": {"name": location},
        "absolute_url": f"https://example.com/{post_id}", "updated_at": "2026-12-01T10:00:00Z",
    }


def response(*jobs):
    return 200, {"jobs": list(jobs), "meta": {"total": len(jobs)}}


class CollectionTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.run_dir = Path(temp.name) / "run"

    def run_collection(self, fetch):
        with patch("collect_greenhouse.BOARDS", BOARDS):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                exit_code = collect(self.run_dir, fetch=fetch, pause=lambda seconds: None)
        receipt = json.loads((self.run_dir / "run.json").read_text())
        return exit_code, receipt

    def test_scopes_and_deduplicates_by_board_and_posting_id(self):
        first = posting(1, "AI Engineer", "Los Angeles; Berlin; Amsterdam; London")
        second = posting(2, "AI Engineer", "New York City; Bengaluru")
        unrelated = [
            posting(3, "AI Engineer", "Worldwide remote"),
            posting(4, "Software Engineer", "New York"),
            posting(5, "Machine Learning Scientist", "London"),
            posting(6, "Machine Learning Engineer", "Indiana"),
        ]

        def fetch(url):
            return response(first, first, second, *unrelated) if "/one/" in url else response(first)

        exit_code, receipt = self.run_collection(fetch)
        self.assertEqual(exit_code, 0)
        self.assertEqual(receipt["eligible_listings"], 4)
        self.assertEqual(receipt["duplicates_removed"], 1)
        self.assertEqual(receipt["deduplicated_by_market"], {
            "los_angeles": 2, "berlin": 2, "london": 2, "amsterdam": 2, "new_york": 1, "india": 1,
        })
        with (self.run_dir / "all_jobs_dedup.csv").open(newline="") as output:
            rows = list(csv.DictReader(output))
        self.assertEqual([row["id"] for row in rows], ["greenhouse:one:1", "greenhouse:one:2", "greenhouse:two:1"])
        self.assertEqual(rows[0]["source_url"], receipt["boards"]["one"]["url"])
        self.assertEqual(rows[0]["source_updated_at"], "2026-12-01T10:00:00Z")

    def test_all_sources_fail(self):
        def fetch(url):
            raise URLError("unavailable")

        exit_code, receipt = self.run_collection(fetch)
        self.assertEqual(exit_code, 1)
        self.assertEqual(receipt["status"], "all_sources_failed")
        self.assertEqual(receipt["boards_successful"], 0)
        self.assertFalse((self.run_dir / "all_jobs.csv").exists())

    def test_zero_eligible_fails(self):
        exit_code, receipt = self.run_collection(lambda url: response(posting(1, "AI Engineer", "Paris")))
        self.assertEqual(exit_code, 1)
        self.assertEqual(receipt["status"], "zero_eligible")
        self.assertEqual(receipt["boards_successful"], 2)

    def test_partial_run_keeps_eligible_output(self):
        def fetch(url):
            if "/two/" in url:
                return 200, {"jobs": [], "meta": {"total": 1}}
            return response(posting(1, "ML Engineer", "Berlin"))

        exit_code, receipt = self.run_collection(fetch)
        self.assertEqual(exit_code, 1)
        self.assertEqual(receipt["status"], "partial")
        self.assertEqual(receipt["eligible_listings"], 1)
        self.assertTrue((self.run_dir / "all_jobs_dedup.csv").exists())

    def test_rate_limit_stops_requests(self):
        calls = []

        def fetch(url):
            calls.append(url)
            raise HTTPError(url, 429, "Too Many Requests", {"Retry-After": "60"}, None)

        exit_code, receipt = self.run_collection(fetch)
        self.assertEqual(exit_code, 1)
        self.assertEqual(len(calls), 1)
        self.assertEqual(receipt["boards"]["one"]["retry_after"], "60")
        self.assertIn("Skipped", receipt["boards"]["two"]["error"])

    def test_legacy_cli_fails_before_network(self):
        script = Path(__file__).with_name("scrape_builtin_requests.py")
        result = subprocess.run([sys.executable, "-S", str(script)], capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Built In collection is suspended", result.stderr)


if __name__ == "__main__":
    unittest.main()
