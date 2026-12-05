#!/usr/bin/env python3
"""Stage a small employer-board sample using the public Greenhouse Job Board API (shared collector)."""
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from field_guide_core import greenhouse
from guide_config import GREENHOUSE

BOARDS = dict(GREENHOUSE.boards)


def collect(run_dir, *, fetch=None, pause=None):
    kwargs = {} if pause is None else {"pause": pause}
    return greenhouse.collect(replace(GREENHOUSE, boards=BOARDS), run_dir, fetch=fetch, **kwargs)


def main():
    return greenhouse.main(replace(GREENHOUSE, boards=BOARDS))


if __name__ == "__main__":
    sys.exit(main())
