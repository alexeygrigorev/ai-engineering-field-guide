@STYLING.md

The `wiki/` directory is an LLM-maintained knowledge wiki; when working in it, follow its schema in `wiki/CLAUDE.md`.

## Scrape

When Alexey says «scrape», «скрейп», «crawl» or «fetch jobs», he means the usual Built In collection for this guide. Run it yourself in the same turn, from `job-market/_internal/`, in this order. `{YYYYMMDD}` is today's date.

1. Scrape the Built In listings: `python scrapers/scrape_builtin_requests.py`
2. Deduplicate against the global list: `python scrapers/clean_dedup.py all_jobs_{YYYYMMDD}.csv`
3. Download the job pages: `python scrapers/download_all_html.py --csv all_jobs_{YYYYMMDD}_dedup.csv`
4. Extract the raw YAML: `python scrapers/extract_from_html.py --all --csv all_jobs_{YYYYMMDD}_dedup.csv`
5. Enrich with the LLM: `python extract_llm.py --all --csv all_jobs_{YYYYMMDD}_dedup.csv`

Report the number of jobs after each step: scraped, deduplicated, downloaded, extracted, enriched. A 401, 403 or 429, or a failed step, is reported with its error and nothing partial is committed. After step 5 run `eval/run_checks.sh`, then commit «Add {date} Built In crawl» and push to `main`. Stage the crawl by name: `job-market/_internal/jobs/builtin`, `job-market/_internal/data/scrapes/{YYYY-MM-DD}`, `job-market/_internal/data/all_jobs_dedup.csv`, `job-market/data_raw/{YYYY-MM-DD}` and `job-market/data_structured/{YYYY-MM-DD}`.

Scrape output that is not for git goes only to gitignored folders (Alexey, 2026-12-19: «untracked files shouldn't be pushed … use only gitignored folders»): the job pages in `job-market/_internal/jobs/raw/`, eval and extraction runs in `job-market/_internal/run*/` and `job-market/_internal/eval/run*/`, and `.local/`. Before a commit, `git status --porcelain` must not list such output. When a step writes a new folder, add it to `.gitignore` and to `NOT_FOR_GIT` in `scrapers/test_scrape_output_is_ignored.py` first; CI fails on an unignored output folder and on a tracked output file. Stage named paths, never `git add -A` or `git add .`: that is how 3,210 job pages and eval batches were pushed on 2026-12-18. The job pages of 2026-02-04 to 2026-09-23 under `jobs/raw/` were tracked before this rule and stay as they are until Alexey decides.

Built In is the only collection source (Alexey, 2026-12-03: «the new one should be just builtin just like ai eng field guide»; 2026-12-05: «Давай сделаем это через тоже built-in, как мы делали все прошлые скрейпы»; 2026-12-17: «greenhouse? where is it coming from? I needed the usual builtin scrape»). Do not suspend the collection and do not run another source in its place. The Greenhouse side sample is deleted (Alexey, 2026-12-17: «greenchouse remove»); `scrapers/test_builtin_is_the_only_source.py` refuses a second source. No `robots.txt` or Terms of Use check comes before the collection or stops it (Alexey, 2026-12-17: «we don't check robots»). Only Alexey changes the source.
