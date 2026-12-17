@STYLING.md

The `wiki/` directory is an LLM-maintained knowledge wiki; when working in it, follow its schema in `wiki/CLAUDE.md`.

## Scrape

When Alexey says «scrape», «скрейп», «crawl» or «fetch jobs», he means the usual Built In collection for this guide. Run it yourself in the same turn, from `job-market/_internal/`, in this order. `{YYYYMMDD}` is today's date.

1. Scrape the Built In listings: `python scrapers/scrape_builtin_requests.py`
2. Deduplicate against the global list: `python scrapers/clean_dedup.py all_jobs_{YYYYMMDD}.csv`
3. Download the job pages: `python scrapers/download_all_html.py --csv all_jobs_{YYYYMMDD}_dedup.csv`
4. Extract the raw YAML: `python scrapers/extract_from_html.py --all --csv all_jobs_{YYYYMMDD}_dedup.csv`
5. Enrich with the LLM: `python extract_llm.py --all --csv all_jobs_{YYYYMMDD}_dedup.csv`

Report the number of jobs after each step: scraped, deduplicated, downloaded, extracted, enriched. A 401, 403 or 429, or a failed step, is reported with its error and nothing partial is committed. After step 5 run `eval/run_checks.sh`, then commit «Add {date} Built In crawl» and push to `main`.

Built In is the only collection source (Alexey, 2026-12-03: «the new one should be just builtin just like ai eng field guide»; 2026-12-05: «Давай сделаем это через тоже built-in, как мы делали все прошлые скрейпы»; 2026-12-17: «greenhouse? where is it coming from? I needed the usual builtin scrape»). Do not suspend the collection and do not run another source in its place. The Greenhouse side sample is deleted (Alexey, 2026-12-17: «greenchouse remove»); `scrapers/test_builtin_is_the_only_source.py` refuses a second source. No `robots.txt` or Terms of Use check comes before the collection or stops it (Alexey, 2026-12-17: «we don't check robots»). Only Alexey changes the source.
