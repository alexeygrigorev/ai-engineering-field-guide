"""Built In is the only collection source for this guide.

A Greenhouse employer-board sample replaced the Built In collection twice: PR 16 (2 Dec 2026)
and the 17 Dec scrape. Alexey (2026-12-17): «greenhouse? where is it coming from? I needed the
usual builtin scrape», «greenchouse remove». This test refuses a second-source collector for good.
"""
import re
import unittest
from pathlib import Path

from instruction_docs import ROOT, instruction_docs

SCRAPERS = Path(__file__).resolve().parent
THIS_TEST = "test_builtin_is_the_only_source.py"
RULE = "the usual builtin scrape"
SECOND_SOURCE = re.compile(r"greenhouse", re.I)


class OnlySourceTest(unittest.TestCase):
    def test_scrapers_carry_no_second_source(self):
        offenders = []
        for path in sorted(SCRAPERS.glob("*.py")):
            if path.name == THIS_TEST:
                continue
            if SECOND_SOURCE.search(path.name) or SECOND_SOURCE.search(path.read_text(encoding="utf-8")):
                offenders.append(path.name)
        self.assertEqual(offenders, [], "a second collection source is back in scrapers/")

    def test_pinned_core_ships_no_second_source(self):
        import field_guide_core

        self.assertFalse(
            hasattr(field_guide_core, "greenhouse"),
            "the pinned field-guide-core ships a second source; bump scrapers/requirements.txt",
        )

    def test_docs_present_no_second_source(self):
        for name in instruction_docs():
            with self.subTest(doc=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                other = [line for line in text.splitlines() if RULE not in line and SECOND_SOURCE.search(line)]
                self.assertEqual(other, [], f"{name} presents a second collection source")


if __name__ == "__main__":
    unittest.main()
