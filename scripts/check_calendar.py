#!/usr/bin/env python3
"""Lint a company-page post calendar written as CSV.

Usage:
    python -I check_calendar.py calendar-2027-01.csv
    python -I check_calendar.py calendar-2027-01.csv --allow "Partner A" --allow "Vendor B"
    python -I check_calendar.py calendar-2027-01.csv --banned banned.txt --holidays holidays.txt
    python -I check_calendar.py calendar-2027-01.csv --allow-weekend

Columns, in this order: date,time,theme,type,copy,asset,status
(see references/calendar-format.md for the field rules).

Checks, one category each: header and fields, dates, date gaps, weekend posts,
duplicate dates, theme per week, post type mix, copy length, repeated openers,
repeated copy, banned brand names, dashes in copy.

Each category prints one summary line (OK, WARN or FAIL). Violations print under
it with the row number and the date. Exit code is always 0.
Score: categories with OK count 1, WARN counts 0.5, FAIL counts 0, divided by the
number of categories, times 100.
"""
import argparse
import csv
import datetime as dt
import re
import sys
from collections import Counter, defaultdict

COLUMNS = ["date", "time", "theme", "type", "copy", "asset", "status"]
TYPES = {"insight", "case", "how-to", "hiring", "event", "question"}
STATUSES = {"draft", "ready", "scheduled", "posted"}
MIN_CHARS = 60
WARN_CHARS = 1000
FAIL_CHARS = 3000
OPENER_WORDS = 3
OPENER_WINDOW = 5
TYPE_SHARE_MAX = 0.40
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
DASH_RE = re.compile("[\u2013\u2014]")
WORD_RE = re.compile(r"[a-z0-9']+")

DEFAULT_BANNED = [
    "Microsoft", "Azure", "Google", "Amazon", "AWS", "OpenAI", "ChatGPT",
    "Anthropic", "Claude", "Gemini", "Copilot", "Codex", "Nvidia", "Salesforce",
    "SAP", "Oracle", "Figma", "Higgsfield",
]


class Result:
    """One category: a status, a one-line summary, and detail lines."""

    def __init__(self, name, status, summary, details=None):
        self.name = name
        self.status = status
        self.summary = summary
        self.details = details or []


def read_list(path):
    items = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.split("#", 1)[0].strip()
            if line:
                items.append(line)
    return items


def unescape_copy(text):
    return text.replace("\\n", "\n")


def load_rows(path):
    """Return (header, rows). Each row is (row_number, list_of_fields)."""
    with open(path, encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader, [])
        rows = []
        for idx, fields in enumerate(reader, start=2):
            if not any(f.strip() for f in fields):
                continue
            rows.append((idx, fields))
    return header, rows


def parse_row(fields):
    """Map a row to a dict. Missing fields become empty strings."""
    padded = list(fields) + [""] * (len(COLUMNS) - len(fields))
    return dict(zip(COLUMNS, [f.strip() for f in padded[: len(COLUMNS)]]))


def working_days(first, last, holidays, allow_weekend):
    days = []
    cur = first
    while cur <= last:
        is_weekend = cur.weekday() >= 5
        if allow_weekend or not is_weekend:
            if cur not in holidays:
                days.append(cur)
        cur += dt.timedelta(days=1)
    return days


def check_header_and_fields(header, rows):
    details = []
    if header != COLUMNS:
        return Result("header", "FAIL", "header does not match the required columns",
                      [f"found: {','.join(header)}", f"need:  {','.join(COLUMNS)}"])
    bad = 0
    for num, fields in rows:
        if len(fields) != len(COLUMNS):
            bad += 1
            details.append(f"row {num}: {len(fields)} fields, need {len(COLUMNS)} (check quoting)")
            continue
        rec = parse_row(fields)
        if rec["status"] not in STATUSES:
            bad += 1
            details.append(f"row {num}: status '{rec['status']}' is not one of {sorted(STATUSES)}")
        if not TIME_RE.match(rec["time"]):
            bad += 1
            details.append(f"row {num}: time '{rec['time']}' is not 24-hour HH:MM")
        if not rec["theme"]:
            bad += 1
            details.append(f"row {num}: theme is empty")
        if rec["type"] not in TYPES:
            bad += 1
            details.append(f"row {num}: type '{rec['type']}' is not one of {sorted(TYPES)}")
        if not rec["asset"]:
            details.append(f"row {num} (WARN): asset is empty; use a file name or text-only")
    if bad:
        return Result("fields", "FAIL", f"{bad} row(s) with field problems", details)
    warns = [d for d in details if "(WARN)" in d]
    if warns:
        return Result("fields", "WARN", f"{len(warns)} row(s) with an empty asset", details)
    return Result("fields", "OK", "every row has valid fields")


def check_dates(rows, allow_weekend, holidays):
    """Return (Result list, parsed dates by row number)."""
    results = []
    parsed = {}
    bad_dates, weekend, dup_details, order = [], [], [], []
    seen = defaultdict(list)
    prev = None
    for num, fields in rows:
        if len(fields) != len(COLUMNS):
            continue
        rec = parse_row(fields)
        try:
            day = dt.date.fromisoformat(rec["date"])
        except ValueError:
            bad_dates.append(f"row {num}: date '{rec['date']}' is not YYYY-MM-DD")
            continue
        parsed[num] = day
        seen[day].append(num)
        if day.weekday() >= 5 and not allow_weekend:
            weekend.append(f"row {num}: {day.isoformat()} is a {day.strftime('%A')}")
        if day in holidays:
            weekend.append(f"row {num}: {day.isoformat()} is on the holiday list")
        if prev is not None and day < prev:
            order.append(f"row {num}: {day.isoformat()} comes after {prev.isoformat()}")
        prev = day if prev is None or day > prev else prev
    for day, nums in sorted(seen.items()):
        if len(nums) > 1:
            dup_details.append(f"{day.isoformat()} appears in rows {', '.join(map(str, nums))}")

    results.append(Result("dates", "FAIL" if bad_dates else "OK",
                          f"{len(bad_dates)} unreadable date(s)" if bad_dates else "all dates parse",
                          bad_dates))
    results.append(Result("duplicate dates", "FAIL" if dup_details else "OK",
                          f"{len(dup_details)} date(s) used twice" if dup_details else "no duplicate dates",
                          dup_details))
    results.append(Result("weekend and holiday posts", "FAIL" if weekend else "OK",
                          f"{len(weekend)} post(s) on a weekend or holiday" if weekend
                          else "no weekend or holiday posts", weekend))
    results.append(Result("date order", "WARN" if order else "OK",
                          f"{len(order)} row(s) out of date order" if order else "rows are in date order",
                          order))
    return results, parsed


def check_gaps(parsed, holidays, allow_weekend):
    if not parsed:
        return Result("date gaps", "FAIL", "no valid dates to check for gaps")
    days_present = set(parsed.values())
    first, last = min(days_present), max(days_present)
    expected = working_days(first, last, holidays, allow_weekend)
    missing = [d for d in expected if d not in days_present]
    details = [f"missing working day {d.isoformat()} ({d.strftime('%A')})" for d in missing]
    if not missing:
        return Result("date gaps", "OK", f"one post on each of {len(expected)} working days")
    return Result("date gaps", "FAIL", f"{len(missing)} working day(s) with no post", details)


def check_themes(rows, parsed):
    by_week = defaultdict(set)
    rows_by_week = defaultdict(list)
    for num, fields in rows:
        if num not in parsed or len(fields) != len(COLUMNS):
            continue
        rec = parse_row(fields)
        iso = parsed[num].isocalendar()
        key = f"{iso[0]}-W{iso[1]:02d}"
        by_week[key].add(rec["theme"])
        rows_by_week[key].append(num)
    details = []
    for key in sorted(by_week):
        if len(by_week[key]) > 1:
            details.append(f"week {key} has {len(by_week[key])} themes: {sorted(by_week[key])}")
    if details:
        return Result("theme per week", "WARN", f"{len(details)} week(s) with more than one theme", details)
    return Result("theme per week", "OK", f"{len(by_week)} week(s), one theme each")


def check_mix(rows):
    counts = Counter()
    total = 0
    for _, fields in rows:
        if len(fields) != len(COLUMNS):
            continue
        counts[parse_row(fields)["type"]] += 1
        total += 1
    details = []
    for kind, n in counts.most_common():
        share = n / total if total else 0
        if share > TYPE_SHARE_MAX:
            details.append(f"type '{kind}' is {share:.0%} of rows (limit {TYPE_SHARE_MAX:.0%})")
    back = []
    last = None
    for num, fields in rows:
        if len(fields) != len(COLUMNS):
            continue
        kind = parse_row(fields)["type"]
        if kind == last:
            back.append(f"row {num}: '{kind}' follows the same type")
        last = kind
    details.extend(back)
    summary = "type mix within limits" if not details else f"{len(details)} mix issue(s)"
    if not details:
        summary = f"{len(counts)} types used, none above {TYPE_SHARE_MAX:.0%}"
    status = "WARN" if details else "OK"
    return Result("post type mix", status, summary, details)


def copy_of(fields):
    return unescape_copy(parse_row(fields)["copy"])


def check_copy_length(rows, parsed):
    fails, warns = [], []
    for num, fields in rows:
        if len(fields) != len(COLUMNS):
            continue
        text = copy_of(fields)
        n = len(text)
        day = parsed.get(num)
        label = f"row {num} ({day.isoformat()})" if day else f"row {num}"
        if n < MIN_CHARS:
            fails.append(f"{label}: copy is {n} characters, minimum {MIN_CHARS}")
        elif n > FAIL_CHARS:
            fails.append(f"{label}: copy is {n} characters, maximum {FAIL_CHARS}")
        elif n > WARN_CHARS:
            warns.append(f"{label}: copy is {n} characters, over {WARN_CHARS}; split or trim")
    if fails:
        return Result("copy length", "FAIL", f"{len(fails)} copy length failure(s)", fails + warns)
    if warns:
        return Result("copy length", "WARN", f"{len(warns)} long post(s)", warns)
    return Result("copy length", "OK", f"every post is between {MIN_CHARS} and {WARN_CHARS} characters")


def opener_of(text):
    words = WORD_RE.findall(text.lower())
    return " ".join(words[:OPENER_WORDS])


def check_openers(rows, parsed):
    details = []
    window = []
    for num, fields in rows:
        if len(fields) != len(COLUMNS):
            continue
        op = opener_of(copy_of(fields))
        if not op:
            continue
        for prev_num, prev_op in window[-(OPENER_WINDOW - 1):]:
            if prev_op == op:
                details.append(f"row {num} opens with '{op}', same as row {prev_num}")
                break
        window.append((num, op))
    if details:
        return Result("repeated openers", "WARN", f"{len(details)} repeated opener(s) in a 5-post window", details)
    return Result("repeated openers", "OK", "no opener repeats inside a 5-post window")


def check_repeated_copy(rows):
    seen = {}
    details = []
    for num, fields in rows:
        if len(fields) != len(COLUMNS):
            continue
        text = " ".join(copy_of(fields).lower().split())
        if not text:
            continue
        if text in seen:
            details.append(f"row {num} repeats the copy of row {seen[text]}")
        else:
            seen[text] = num
    if details:
        return Result("repeated copy", "FAIL", f"{len(details)} repeated post(s)", details)
    return Result("repeated copy", "OK", "no post repeats another post")


def check_banned(rows, banned):
    details = []
    patterns = [(name, re.compile(r"\b" + re.escape(name) + r"\b", re.IGNORECASE)) for name in banned]
    for num, fields in rows:
        if len(fields) != len(COLUMNS):
            continue
        rec = parse_row(fields)
        blob = " | ".join([rec["theme"], copy_of(fields)])
        for name, pat in patterns:
            if pat.search(blob):
                details.append(f"row {num}: banned brand name '{name}' in theme or copy")
    if details:
        return Result("banned brand names", "FAIL", f"{len(details)} banned name hit(s)", details)
    return Result("banned brand names", "OK", f"none of {len(banned)} listed names appear")


def check_dashes(rows):
    details = []
    for num, fields in rows:
        if len(fields) != len(COLUMNS):
            continue
        rec = parse_row(fields)
        for field in ("theme", "copy"):
            value = copy_of(fields) if field == "copy" else rec[field]
            if DASH_RE.search(value):
                details.append(f"row {num}: em or en dash in {field}")
    if details:
        return Result("dashes", "FAIL", f"{len(details)} dash(es) in copy or theme", details)
    return Result("dashes", "OK", "no em or en dashes in copy or theme")


def run(path, allow, banned_extra, holidays, allow_weekend, banned_file):
    banned = list(DEFAULT_BANNED)
    if banned_file:
        banned = read_list(banned_file)
    allow_set = {a.lower() for a in allow}
    banned = [b for b in banned if b.lower() not in allow_set]
    banned.extend(banned_extra)

    header, rows = load_rows(path)
    results = [check_header_and_fields(header, rows)]
    if header != COLUMNS:
        return results, None
    date_results, parsed = check_dates(rows, allow_weekend, holidays)
    results.extend(date_results)
    results.append(check_gaps(parsed, holidays, allow_weekend))
    results.append(check_themes(rows, parsed))
    results.append(check_mix(rows))
    results.append(check_copy_length(rows, parsed))
    results.append(check_openers(rows, parsed))
    results.append(check_repeated_copy(rows))
    results.append(check_banned(rows, banned))
    results.append(check_dashes(rows))
    return results, (len(rows), parsed)


def main():
    parser = argparse.ArgumentParser(description="Lint a company-page post calendar (CSV).")
    parser.add_argument("path", help="calendar CSV, for example calendar-2027-01.csv")
    parser.add_argument("--allow", action="append", default=[],
                        help="partner or vendor name approved for this month (repeatable)")
    parser.add_argument("--banned", metavar="FILE",
                        help="replace the default banned list with one name per line")
    parser.add_argument("--ban", action="append", default=[],
                        help="add one more banned name (repeatable)")
    parser.add_argument("--holidays", metavar="FILE",
                        help="ISO dates (YYYY-MM-DD), one per line, treated as non-posting days")
    parser.add_argument("--allow-weekend", action="store_true",
                        help="do not flag weekend posts or count weekends as working days")
    args = parser.parse_args()

    try:
        holidays = set()
        if args.holidays:
            for line in read_list(args.holidays):
                holidays.add(dt.date.fromisoformat(line))
        results, meta = run(args.path, args.allow, args.ban, holidays,
                            args.allow_weekend, args.banned)
    except (OSError, ValueError, csv.Error) as exc:
        results = [Result("input", "FAIL", f"could not read calendar: {exc}")]
        meta = None

    if meta:
        count, parsed = meta
        if parsed:
            first, last = min(parsed.values()), max(parsed.values())
            print(f"Rows: {count}  Range: {first.isoformat()} to {last.isoformat()}")
        else:
            print(f"Rows: {count}")
    for res in results:
        print(f"{res.status:<5} {res.name}: {res.summary}")
        for line in res.details:
            print(f"      {line}")

    total = len(results)
    ok = sum(1 for r in results if r.status == "OK")
    warn = sum(1 for r in results if r.status == "WARN")
    fail = sum(1 for r in results if r.status == "FAIL")
    score = round(100 * (ok + 0.5 * warn) / total) if total else 0
    print(f"\nScore: {score}/100  (OK {ok}, WARN {warn}, FAIL {fail})")
    sys.exit(0)


if __name__ == "__main__":
    main()
