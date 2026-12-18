"""Scrape output that is not for git lives only in gitignored folders.

An `git add -A` on 18 Dec 2026 pushed 3,210 raw job pages and eval batches that carry
posting prose (removed from history the next day). The `.gitignore` rule `jobs/raw` was
anchored at the repository
root and had not matched `job-market/_internal/jobs/raw/` since the folder moved, so every
new page showed as untracked. Alexey (2026-12-19): «untracked files shouldn't be pushed …
use only gitignored folders». This test refuses both halves for good.
"""
import subprocess
import unittest

from instruction_docs import ROOT

RULE = "gitignored folders"

# Folders the pipeline writes to and git never takes, each with a file a run creates there.
# A new output folder is added here first: the test then fails until `.gitignore` covers it.
NOT_FOR_GIT = (
    ("job-market/_internal/jobs/raw", "2026-12-17/1234567_Company_Title.html"),
    ("job-market/_internal/run1", "manifest.json"),
    ("job-market/_internal/run_flash_53", "batch_1.md"),
    ("job-market/_internal/eval/run", "manifest.json"),
    (".local", "hub2-prompts/session.txt"),
)

# Job pages tracked before the rule. They stay as they are until Alexey decides about them.
RAW = "job-market/_internal/jobs/raw/"
TRACKED_RAW_DATES = (
    "2026-02-04", "2026-02-27", "2026-03-27", "2026-04-22", "2026-05-29",
    "2026-06-25", "2026-07-22", "2026-08-25", "2026-09-23",
)


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)


def unignored_samples():
    """Output files a run creates that `.gitignore` does not cover."""
    return [
        f"{folder}/" for folder, name in NOT_FOR_GIT
        if git("check-ignore", "-q", f"{folder}/{name}").returncode != 0
    ]


def tracked_output(tracked):
    """Tracked files inside the output folders, the earlier job pages aside."""
    folders = tuple(f"{folder}/" for folder, _ in NOT_FOR_GIT)
    kept = tuple(f"{RAW}{date}/" for date in TRACKED_RAW_DATES)
    return [name for name in tracked if name.startswith(folders) and not name.startswith(kept)]


class ScrapeOutputTest(unittest.TestCase):
    def test_agents_keeps_the_rule(self):
        self.assertIn(RULE, (ROOT / "AGENTS.md").read_text(encoding="utf-8"), "AGENTS.md lost the rule")

    def test_output_folders_are_ignored(self):
        self.assertEqual(unignored_samples(), [], "add these output folders to .gitignore")

    def test_no_output_is_tracked(self):
        listed = git("ls-files", "-z")
        self.assertEqual(listed.returncode, 0, listed.stderr)
        self.assertEqual(tracked_output([name for name in listed.stdout.split("\0") if name]), [],
                         "scrape output is tracked; take it out of the commit")

    def test_an_output_file_is_recognized(self):
        pages = [f"{RAW}2026-12-17/1234567_Company_Title.html", f"{RAW}2026-11-06/1234567_Company_Title.html"]
        runs = ["job-market/_internal/run_flash_53/batch_1.md", "job-market/_internal/run1/manifest.json",
                "job-market/_internal/eval/run/manifest.json", ".local/hub2-prompts/session.txt"]
        self.assertEqual(tracked_output(pages + runs), pages + runs)

    def test_committed_data_and_the_earlier_pages_pass(self):
        kept = ["job-market/data_raw/2026-12-17/1234567_A_B.yaml",
                "job-market/data_structured/2026-12-17/1234567_A_B.yaml",
                "job-market/_internal/jobs/builtin/us_20261217.json",
                "job-market/_internal/data/scrapes/2026-12-17/all_jobs.csv",
                "job-market/_internal/eval/manifest.json",
                f"{RAW}2026-09-23/1234567_Company_Title.html"]
        self.assertEqual(tracked_output(kept), [])


if __name__ == "__main__":
    unittest.main()
