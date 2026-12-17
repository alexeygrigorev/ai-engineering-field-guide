"""The guide's instruction docs never ask for a robots.txt or Terms of Use check.

A robots sentence in PIPELINE.md and an intake criterion that said "first successful
permitted fetch" stopped the Built In collection in PR 16. Alexey (2026-12-17):
"we don't check robots". This test refuses that wording for good.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOCS = (
    "AGENTS.md",
    "README.md",
    "job-market/README.md",
    "job-market/_internal/PIPELINE.md",
    "job-market/_internal/extract_process.md",
    ".claude/commands/fetch-jobs.md",
)
RULE = "we don't check robots"

# A line that treats a source's robots.txt or Terms of Use as a reason to check, stop or ask.
# The line carrying RULE is the rule itself and is skipped.
STOP_WORDING = (
    r"robots?\W{0,12}(and|or|/)\W{0,6}(tos|terms)",
    r"robots.{0,60}(disallow|refus|prohibit|forbid|restrict|not permitted|suspend|circumvent)",
    r"(disallow|refus|prohibit|forbid|restrict|circumvent).{0,60}robots",
    r"terms of use\W{0,80}(restrict|prohibit|forbid)\w*\W{0,60}(automated|scrap|crawl|collect|access)",
    r"permitted fetch",
    r"refuses collection",
)

# Sentences that stopped the Built In collection before the rule.
REMOVED = (
    "robots.txt disallows the search URLs and the Community Terms of Use prohibit automated access",
    "Never add proxy routing, credential handling or robots/ToS circumvention.",
    "Verify actual collection started with a run/pane receipt and first successful permitted fetch "
    "or partial output; if the documented source refuses collection, stop and provide the exact evidence.",
)


def stop_lines(text):
    kept = (line for line in text.splitlines() if RULE not in line)
    return [line for line in kept if any(re.search(p, line, re.I) for p in STOP_WORDING)]


class DocsTest(unittest.TestCase):
    def test_agents_keeps_the_rule(self):
        self.assertIn(RULE, (ROOT / "AGENTS.md").read_text(encoding="utf-8"), "AGENTS.md lost the rule")

    def test_docs_carry_no_stop_wording(self):
        for name in DOCS:
            with self.subTest(doc=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                self.assertEqual(stop_lines(text), [], f"{name} asks for a robots.txt or Terms of Use check")

    def test_removed_sentences_are_recognized(self):
        for sentence in REMOVED:
            with self.subTest(sentence=sentence[:40]):
                self.assertEqual(stop_lines(sentence), [sentence])

    def test_the_rule_line_itself_passes(self):
        rule = "No `robots.txt` or Terms of Use check comes before the collection or stops it (Alexey, 2026-12-17: «we don't check robots»)."
        self.assertEqual(stop_lines(rule), [])


if __name__ == "__main__":
    unittest.main()
