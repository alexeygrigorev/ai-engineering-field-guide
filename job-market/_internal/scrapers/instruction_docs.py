"""The guide's tracked instruction docs: what an agent reads before it works, never reader content."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# The docs a scrape session reads. Each one must stay tracked; the others are found by pattern.
FIXED = (
    "AGENTS.md",
    "README.md",
    "job-market/README.md",
    "job-market/_internal/PIPELINE.md",
    "job-market/_internal/extract_process.md",
    ".claude/commands/fetch-jobs.md",
)


def instruction_docs():
    """Every tracked agent file, command, pipeline note and the fixed docs above."""
    listed = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True)
    return tuple(
        name for name in listed.stdout.splitlines()
        if name in FIXED
        or (name.startswith(".claude/") and name.endswith(".md"))
        or name.endswith(("/AGENTS.md", "/CLAUDE.md"))
        or (name.startswith("job-market/_internal/") and name.count("/") == 2 and name.endswith(".md"))
    )
