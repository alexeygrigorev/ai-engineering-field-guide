Run the usual Built In collection for a new month. The five steps and their commands are in [AGENTS.md](../../AGENTS.md#scrape); execute them sequentially from `job-market/_internal/` and replace `{YYYYMMDD}` with today's date.

After each step, report the output (number of jobs scraped, deduplicated, downloaded, extracted, enriched). If a step fails, stop and report the error.

Working directory: `job-market/_internal/`
