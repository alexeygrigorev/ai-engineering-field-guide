Run one staged Greenhouse employer-board sample from the repository root.

```bash
pip install -r job-market/_internal/scrapers/requirements.txt
python3 -u job-market/_internal/scrapers/collect_greenhouse.py
```

Report the run receipt, per-board fetch outcomes, eligible and deduplicated
listing totals, and coverage across the six historical markets. An unsuccessful
exit requires reporting the receipt's error or zero-result status.

Keep the output under the ignored `.tmp/job-market/` directory. The Greenhouse
sample has different employer coverage and eligibility rules from historical
Built In snapshots. See [the pipeline runbook](../../job-market/_internal/PIPELINE.md)
for the source restrictions and scope.
