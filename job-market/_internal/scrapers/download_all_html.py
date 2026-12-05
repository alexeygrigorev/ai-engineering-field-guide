#!/usr/bin/env python3
"""Entry point kept for reprocessing the stored Built In corpus; the implementation lives in field-guide-core."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from field_guide_core import cli
from guide_config import CONFIG

if __name__ == "__main__":
    cli.run(CONFIG, "download")
