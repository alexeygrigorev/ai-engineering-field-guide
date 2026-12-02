#!/usr/bin/env python3
"""Stage a small employer-board sample using the public Greenhouse Job Board API."""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pipeline_paths import JOB_MARKET_ROOT, LISTING_CSV_FIELDS

SOURCE = "greenhouse_employer_board_sample"
STAGING_ROOT = JOB_MARKET_ROOT.parent / ".tmp" / "job-market" / SOURCE
BOARDS = {
    "anthropic": "Anthropic",
    "cloudflare": "Cloudflare",
    "databricks": "Databricks",
    "elastic": "Elastic",
    "mongodb": "MongoDB",
}
API_URL = "https://boards-api.greenhouse.io/v1/boards/{board}/jobs"
AI_TITLE = re.compile(
    r"\b(?:ai|ml|llms?|artificial intelligence|machine learning|deep learning|"
    r"generative ai|gen[ -]?ai)\b", re.IGNORECASE
)
ENGINEER_TITLE = re.compile(r"\bengineers?\b", re.IGNORECASE)
MARKETS = {
    "los_angeles": r"los angeles",
    "berlin": r"berlin",
    "london": r"london",
    "amsterdam": r"amsterdam",
    "new_york": r"new york(?: city)?|nyc",
    "india": (
        r"india|bengaluru|bangalore|hyderabad|mumbai|pune|chennai|"
        r"gurugram|gurgaon|noida|(?:new )?delhi|kolkata"
    ),
}
MARKET_PATTERNS = {
    market: re.compile(rf"\b(?:{names})\b", re.IGNORECASE)
    for market, names in MARKETS.items()
}
CSV_FIELDS = LISTING_CSV_FIELDS + (
    "source", "source_board", "source_post_id", "source_url", "source_updated_at", "markets",
)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def now():
    return datetime.now(timezone.utc)


def fetch_board(url):
    request = Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "AIEngineeringFieldGuide/1.0",
    })
    opener = build_opener(ProxyHandler({}), NoRedirect())
    with opener.open(request, timeout=30) as response:
        return response.status, json.load(response)


def listing_rows(board, company, url, payload, scraped_date):
    jobs = payload["jobs"]
    if not isinstance(jobs, list) or payload["meta"]["total"] != len(jobs):
        raise ValueError("Invalid or incomplete Greenhouse jobs list")

    rows = []
    for job in jobs:
        title = job["title"]
        location = job["location"]["name"]
        post_id = job["id"]
        link = job["absolute_url"]
        if not (
            isinstance(title, str) and isinstance(location, str)
            and type(post_id) is int and post_id > 0
            and isinstance(link, str) and link.startswith("https://")
        ):
            raise ValueError("Invalid Greenhouse posting fields")
        markets = [market for market, pattern in MARKET_PATTERNS.items() if pattern.search(location)]
        if not (markets and AI_TITLE.search(title) and ENGINEER_TITLE.search(title)):
            continue
        rows.append({
            "title": title,
            "company": company,
            "location": location,
            "link": link,
            "id": f"greenhouse:{board}:{post_id}",
            "scraped_date": scraped_date,
            "source": SOURCE,
            "source_board": board,
            "source_post_id": post_id,
            "source_url": url,
            "source_updated_at": job.get("updated_at"),
            "markets": "|".join(markets),
        })
    return rows


def count_markets(rows):
    counts = dict.fromkeys(MARKETS, 0)
    for row in rows:
        for market in row["markets"].split("|"):
            counts[market] += 1
    return counts


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def collect(run_dir, *, fetch=fetch_board, pause=time.sleep):
    start = now()
    run_dir.mkdir(parents=True, exist_ok=False)
    print(f"START {start.isoformat()} {SOURCE} {run_dir}", flush=True)

    rows = []
    results = {}
    stopped = False
    for board, company in BOARDS.items():
        url = API_URL.format(board=board)
        result = {"url": url}
        results[board] = result
        if stopped:
            result["error"] = "Skipped after an access restriction or rate limit"
            continue
        try:
            status, payload = fetch(url)
            result["http_status"] = status
            result["fetched_at"] = now().isoformat()
            if status != 200:
                raise ValueError(f"Unexpected HTTP status {status}")
            eligible = listing_rows(board, company, url, payload, start.date().isoformat())
            result.update(postings=len(payload["jobs"]), eligible=len(eligible))
            rows.extend(eligible)
            print(f"HTTP {status} {url} postings={result['postings']} eligible={len(eligible)}", flush=True)
        except HTTPError as exc:
            result["http_status"] = exc.code
            if exc.headers and exc.headers.get("Retry-After"):
                result["retry_after"] = exc.headers["Retry-After"]
            result["error"] = f"HTTP {exc.code}"
            stopped = exc.code in {401, 403, 429} or "retry_after" in result
            exc.close()
        except (URLError, OSError, ValueError, KeyError, TypeError) as exc:
            result["error"] = str(exc)
        if "error" in result:
            print(f"FAILED {url} {result['error']}", file=sys.stderr, flush=True)
        if board != next(reversed(BOARDS)) and not stopped:
            pause(1)

    successful = sum("postings" in result for result in results.values())
    unique = {}
    for row in rows:
        unique.setdefault(row["id"], row)
    deduped = list(unique.values())
    if rows:
        write_csv(run_dir / "all_jobs.csv", rows)
        write_csv(run_dir / "all_jobs_dedup.csv", deduped)

    if not successful:
        status = "all_sources_failed"
    elif not rows:
        status = "zero_eligible"
    elif successful != len(BOARDS):
        status = "partial"
    else:
        status = "success"
    summary = {
        "source": SOURCE,
        "run_id": run_dir.name,
        "started_at": start.isoformat(),
        "finished_at": now().isoformat(),
        "status": status,
        "boards": results,
        "boards_successful": successful,
        "board_postings": sum(result.get("postings", 0) for result in results.values()),
        "eligible_listings": len(rows),
        "deduplicated_listings": len(deduped),
        "duplicates_removed": len(rows) - len(deduped),
        "eligible_by_market": count_markets(rows),
        "deduplicated_by_market": count_markets(deduped),
    }
    receipt = run_dir / "run.json"
    with receipt.open("x", encoding="utf-8") as output:
        json.dump(summary, output, indent=2)
        output.write("\n")
    print(f"{status}: {len(rows)} eligible, {len(deduped)} distinct; receipt {receipt}", flush=True)
    return 0 if status == "success" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    run_id = now().strftime("%Y%m%dT%H%M%S%fZ")
    return collect(STAGING_ROOT / run_id)


if __name__ == "__main__":
    sys.exit(main())
