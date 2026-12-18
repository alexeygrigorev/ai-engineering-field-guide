"""The guide's instruction docs never ask for a robots.txt or Terms of Use check.

A robots sentence in PIPELINE.md and an intake criterion that said "first successful
permitted fetch" stopped the Built In collection in PR 16. Alexey (2026-12-17):
"we don't check robots". This test refuses that wording for good.
"""
import re
import unittest

from instruction_docs import FIXED, ROOT, instruction_docs

DOCS = instruction_docs()
RULE = "we don't check robots"

# A line that brings up a source's robots.txt, robots in the crawl sense, ToS or Terms of Use.
# A neutral sentence about them was read as a preflight that stops the collection, so any mention counts.
# The line carrying RULE is the rule itself and is skipped.
STOP_WORDING = (
    r"robots?\.txt",
    r"\brobots?\b.{0,80}(scrap|crawl|fetch|collect|access|spider|http)",
    r"(scrap|crawl|fetch|collect|access|spider|http).{0,80}\brobots?\b",
    r"\btos\b",
    r"terms? of (use|service)",
    r"robots?\W{0,12}(and|or|/)\W{0,6}(tos|terms)",
    r"robots.{0,60}(disallow|refus|prohibit|forbid|restrict|not permitted|suspend|circumvent)",
    r"(disallow|refus|prohibit|forbid|restrict|circumvent).{0,60}robots",
    r"permitted fetch",
    r"refuses collection",
)

# Sentences that stopped or could stop the Built In collection before the rule.
REMOVED = (
    "robots.txt disallows the search URLs and the Community Terms of Use prohibit automated access",
    "Never add proxy routing, credential handling or robots/ToS circumvention.",
    "Verify actual collection started with a run/pane receipt and first successful permitted fetch "
    "or partial output; if the documented source refuses collection, stop and provide the exact evidence.",
    "Check `robots.txt` before scraping.",
    "Confirm the site's Terms of Service allow automated collection.",
)


def stop_lines(text):
    kept = (line for line in text.splitlines() if RULE not in line)
    return [line for line in kept if any(re.search(p, line, re.I) for p in STOP_WORDING)]


class DocsTest(unittest.TestCase):
    def test_agents_keeps_the_rule(self):
        self.assertIn(RULE, (ROOT / "AGENTS.md").read_text(encoding="utf-8"), "AGENTS.md lost the rule")

    def test_every_fixed_doc_is_tracked(self):
        self.assertEqual(sorted(set(FIXED) - set(DOCS)), [], "an instruction doc is gone or renamed")

    def test_docs_bring_up_no_robots_or_tos(self):
        for name in DOCS:
            with self.subTest(doc=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                self.assertEqual(stop_lines(text), [], f"{name} brings up a robots.txt or Terms of Use check")

    def test_removed_sentences_are_recognized(self):
        for sentence in REMOVED:
            with self.subTest(sentence=sentence[:40]):
                self.assertEqual(stop_lines(sentence), [sentence])

    def test_the_rule_line_itself_passes(self):
        rule = "No `robots.txt` or Terms of Use check comes before the collection or stops it (Alexey, 2026-12-17: «we don't check robots»)."
        self.assertEqual(stop_lines(rule), [])


if __name__ == "__main__":
    unittest.main()
