#!/usr/bin/env python3
"""Write a readable job-search history from job_scraper/seen_jobs.json.

`/scrape` already stores every job it has seen in job_scraper/seen_jobs.json
for deduplication. That file is machine state; this tool turns it into three
files a person can read, without loading the growing history into the agent's
context:

- job_scraper/history/<date>.md   - the jobs first seen on <date>, best fit first
- job_scraper/history/all_jobs.csv - every stored job, newest first (opens in Excel / Sheets)
- job_scraper/history/index.md     - one line per day: how many jobs were found and kept

Run after `scrape_state.py store`:

    python3 tools/job_history.py --date YYYY-MM-DD

Every value comes from seen_jobs.json, which holds untrusted posting data, so
Markdown cells are escaped and CSV cells that a spreadsheet would read as a
formula are prefixed with an apostrophe.
"""

import argparse
import csv
import io
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from rank_state import ROOT, STATE, _force_utf8_output

HISTORY_DIR = ROOT / "job_scraper" / "history"

CSV_FIELDS = (
    "first_seen",
    "posted_date",
    "deadline",
    "role_type",
    "title",
    "company",
    "location",
    "work_mode",
    "experience",
    "practice_area",
    "fit",
    "flags",
    "status",
    "skip_reason",
    "rank_score",
    "portal",
    "source",
    "url",
)

FIT_ORDER = {"high": 0, "medium": 1, "low": 2}
SHOWN = ("new", "ranked")
FORMULA_LEAD = ("=", "+", "-", "@", "\t", "\r")


def load_entries(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc
    seen = doc.get("seen") if isinstance(doc, dict) else None
    if not isinstance(seen, dict):
        raise ValueError(f"{path} has no 'seen' map")
    return [dict(entry, key=key) for key, entry in seen.items() if isinstance(entry, dict)]


def text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return "; ".join(text(item) for item in value if item not in (None, ""))
    return " ".join(str(value).split())


def csv_cell(value) -> str:
    cell = text(value)
    return "'" + cell if cell.startswith(FORMULA_LEAD) else cell


def md_cell(value) -> str:
    cell = text(value).replace("\\", "\\\\").replace("|", "\\|")
    for char in "<>[]`*_":
        cell = cell.replace(char, "\\" + char)
    return cell or "-"


def md_link(url) -> str:
    url = text(url)
    if not url.startswith(("https://", "http://")) or any(c in url for c in " <>()[]|"):
        return md_cell(url)
    return f"[Link]({url})"


def sort_key(entry: dict):
    return (FIT_ORDER.get(entry.get("fit"), 3), text(entry.get("deadline")) or "9999", text(entry.get("title")).casefold())


def write_csv(entries: list[dict], path: Path) -> None:
    rows = sorted(entries, key=lambda e: (text(e.get("first_seen")), text(e.get("title")).casefold()))
    rows.reverse()
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(CSV_FIELDS)
    for entry in rows:
        writer.writerow([csv_cell(entry.get(field)) for field in CSV_FIELDS])
    path.write_text(buffer.getvalue(), encoding="utf-8-sig")


def day_digest(entries: list[dict], day: str) -> str:
    today = [e for e in entries if e.get("first_seen") == day]
    shown = sorted((e for e in today if e.get("status") in SHOWN), key=sort_key)
    hidden = sorted((e for e in today if e.get("status") not in SHOWN), key=lambda e: text(e.get("title")).casefold())
    fits = Counter(e.get("fit") for e in shown)
    types = Counter(text(e.get("role_type")) or "job" for e in shown)
    lines = [
        f"# New legal jobs - {day}",
        "",
        f"Kept {len(shown)} new postings ({fits['high']} high, {fits['medium']} medium, {fits['low']} low fit; "
        f"{types['job']} jobs, {types['internship']} internships). Filtered out {len(hidden)}.",
        "",
    ]
    if shown:
        lines += [
            "| # | Fit | Type | Title | Company | Location | Experience | Deadline | Portal | URL |",
            "|---|-----|------|-------|---------|----------|------------|----------|--------|-----|",
        ]
        for number, entry in enumerate(shown, 1):
            title = md_cell(entry.get("title"))
            flags = text(entry.get("flags"))
            if flags:
                title += " ⚠ " + md_cell(flags)
            lines.append(
                "| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
                    number,
                    md_cell(text(entry.get("fit")).capitalize()),
                    md_cell(entry.get("role_type") or "job"),
                    title,
                    md_cell(entry.get("company")),
                    md_cell(entry.get("location")),
                    md_cell(entry.get("experience")),
                    md_cell(entry.get("deadline")),
                    md_cell(entry.get("portal")),
                    md_link(entry.get("url")),
                )
            )
    else:
        lines.append("No new postings passed the filters today.")
    if hidden:
        lines += ["", "## Filtered out", "", "| Title | Company | Reason | URL |", "|-------|---------|--------|-----|"]
        for entry in hidden:
            reason = entry.get("skip_reason") or entry.get("status")
            lines.append(
                f"| {md_cell(entry.get('title'))} | {md_cell(entry.get('company'))} | {md_cell(reason)} | {md_link(entry.get('url'))} |"
            )
    return "\n".join(lines) + "\n"


def index_page(entries: list[dict], out_dir: Path, current_day: str) -> str:
    days: dict[str, list[dict]] = {}
    for entry in entries:
        day = text(entry.get("first_seen"))
        if day:
            days.setdefault(day, []).append(entry)
    lines = [
        "# Job search history",
        "",
        "One row per search day. Open a day's file for the full table, or `all_jobs.csv` for everything.",
        "",
        "| Date | Kept | High | Medium | Low | Internships | Filtered out | Details |",
        "|------|------|------|--------|-----|-------------|--------------|---------|",
    ]
    for day in sorted(days, reverse=True):
        shown = [e for e in days[day] if e.get("status") in SHOWN]
        fits = Counter(e.get("fit") for e in shown)
        interns = sum(1 for e in shown if e.get("role_type") == "internship")
        detail = f"[{day}.md]({day}.md)" if day == current_day or (out_dir / f"{day}.md").is_file() else "-"
        lines.append(
            f"| {md_cell(day)} | {len(shown)} | {fits['high']} | {fits['medium']} | {fits['low']} | {interns} | "
            f"{len(days[day]) - len(shown)} | {detail} |"
        )
    return "\n".join(lines) + "\n"



def main() -> int:
    _force_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--date", default=date.today().isoformat(), help="day whose digest to write (YYYY-MM-DD)")
    parser.add_argument("--state", type=Path, default=STATE, help=argparse.SUPPRESS)
    parser.add_argument("--out", type=Path, default=HISTORY_DIR, help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        date.fromisoformat(args.date)
    except ValueError:
        parser.error("--date must be YYYY-MM-DD")
    try:
        entries = load_entries(args.state)
    except ValueError as exc:
        print(f"job_history: {exc}", file=sys.stderr)
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    digest = args.out / f"{args.date}.md"
    digest.write_text(day_digest(entries, args.date), encoding="utf-8")
    write_csv(entries, args.out / "all_jobs.csv")
    (args.out / "index.md").write_text(index_page(entries, args.out, args.date), encoding="utf-8")
    today = [e for e in entries if e.get("first_seen") == args.date]
    print(
        json.dumps(
            {
                "digest": digest.relative_to(ROOT).as_posix() if digest.is_relative_to(ROOT) else str(digest),
                "kept_today": sum(1 for e in today if e.get("status") in SHOWN),
                "filtered_today": sum(1 for e in today if e.get("status") not in SHOWN),
                "total_jobs": len(entries),
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
