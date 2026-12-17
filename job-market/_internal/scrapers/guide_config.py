"""AI Engineering Field Guide: data layout for the shared collector."""
import sys
from pathlib import Path

INTERNAL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(INTERNAL_ROOT))

from field_guide_core import GuideConfig

from pipeline_paths import JOB_MARKET_ROOT, LISTING_CSV_FIELDS

# Built In is the only collection source (see AGENTS.md § Scrape); the shared layout also reprocesses
# the stored corpus (dedup, extraction) with the shared implementation.
CONFIG = GuideConfig(
    name="AI Engineering",
    root=INTERNAL_ROOT,
    user_agent="AIEngineeringFieldGuide/1.0",
    cities={},
    roles=(),
    data_dir=INTERNAL_ROOT / "data",
    builtin_json_dir=INTERNAL_ROOT / "jobs" / "builtin",
    raw_html_dir=INTERNAL_ROOT / "jobs" / "raw",
    raw_yaml_dir=JOB_MARKET_ROOT / "data_raw",
    structured_yaml_dir=JOB_MARKET_ROOT / "data_structured",
    failed_queue_file=INTERNAL_ROOT / "jobs" / "queue" / "failed_urls.txt",
)
