"""AI Engineering Field Guide: data layout and Greenhouse sample for the shared collector."""
import re
import sys
from pathlib import Path

INTERNAL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(INTERNAL_ROOT))

from field_guide_core import GuideConfig
from field_guide_core.greenhouse import GreenhouseConfig

from pipeline_paths import JOB_MARKET_ROOT, LISTING_CSV_FIELDS

# Built In collection is suspended for this guide (see PIPELINE.md); the layout is kept so the
# stored corpus can still be reprocessed (dedup, extraction) with the shared implementation.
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

SOURCE = "greenhouse_employer_board_sample"
GREENHOUSE = GreenhouseConfig(
    source=SOURCE,
    staging_root=JOB_MARKET_ROOT.parent / ".tmp" / "job-market" / SOURCE,
    boards={
        "anthropic": "Anthropic",
        "cloudflare": "Cloudflare",
        "databricks": "Databricks",
        "elastic": "Elastic",
        "mongodb": "MongoDB",
    },
    markets={
        "los_angeles": r"los angeles",
        "berlin": r"berlin",
        "london": r"london",
        "amsterdam": r"amsterdam",
        "new_york": r"new york(?: city)?|nyc",
        "india": (
            r"india|bengaluru|bangalore|hyderabad|mumbai|pune|chennai|"
            r"gurugram|gurgaon|noida|(?:new )?delhi|kolkata"
        ),
    },
    title_pattern=re.compile(
        r"\b(?:ai|ml|llms?|artificial intelligence|machine learning|deep learning|"
        r"generative ai|gen[ -]?ai)\b", re.IGNORECASE
    ),
    user_agent="AIEngineeringFieldGuide/1.0",
    listing_csv_fields=LISTING_CSV_FIELDS,
)
