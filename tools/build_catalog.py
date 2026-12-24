#!/usr/bin/env python3
"""Scan the Tafsir_Repository books tree, validate JSON, and build catalog files."""

import csv
import json
import os
import re
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = os.path.join(ROOT, "books")
OUT_CSV = os.path.join(ROOT, "MANIFEST.csv")
OUT_MD = os.path.join(ROOT, "CATALOG.md")


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024


def json_meta(obj):
    """Return (title, author, schema) from the first JSON document of a book."""
    if isinstance(obj, dict):
        book = obj.get("book")
        if isinstance(book, dict):
            return (book.get("name") or "", book.get("author") or "", "book-entries")
        if isinstance(book, str):
            return (book, "", "book-pages")
        if "tafsir" in obj:
            return (obj.get("tafsir") or "", obj.get("author") or "", "per-surah")
        return ("", "", "object")
    if isinstance(obj, list):
        if obj and isinstance(obj[0], dict):
            first = obj[0]
            if "tafsir_book" in first:
                title = str(first["tafsir_book"]).lstrip("* ").strip()
                return (title, "", "flat-list")
            if "text" in first:
                return ("", "", "flat-text-list")
        return ("", "", "list")
    return ("", "", "unknown")


def surah_from_name(name):
    stem, _ = os.path.splitext(name)
    if re.fullmatch(r"\d{1,3}", stem):
        n = int(stem)
        if 1 <= n <= 114:
            return n
    return None


def surahs_from_obj(obj):
    """Return a set of surah identifiers (ints) and labels (Arabic names)."""
    numbers = set()
    labels = set()
    if isinstance(obj, dict):
        if isinstance(obj.get("surah"), int):
            numbers.add(obj["surah"])
        ayahs = obj.get("ayahs")
        if isinstance(ayahs, dict):
            numbers.add(int(obj.get("surah", 0)) or 0)
        entries = obj.get("entries")
        if isinstance(entries, list):
            obj = entries
    if isinstance(obj, list):
        for entry in obj:
            if not isinstance(entry, dict):
                continue
            if isinstance(entry.get("surah"), int):
                numbers.add(entry["surah"])
            name = entry.get("surah_name")
            if isinstance(name, str) and name.strip():
                labels.add(name.strip())
    numbers.discard(0)
    return numbers, labels


def compact_missing(numbers):
    missing = sorted(set(range(1, 115)) - numbers)
    if not missing:
        return ""
    parts = []
    start = prev = missing[0]
    for n in missing[1:]:
        if n == prev + 1:
            prev = n
            continue
        parts.append(f"{start}" if start == prev else f"{start}-{prev}")
        start = prev = n
    parts.append(f"{start}" if start == prev else f"{start}-{prev}")
    return ",".join(parts)


def main():
    rows = []
    errors = []
    total_json_bytes = 0
    total_other_bytes = 0
    total_json_files = 0
    total_other_files = 0

    book_dirs = sorted(
        (d for d in os.listdir(BOOKS) if os.path.isdir(os.path.join(BOOKS, d))),
        key=lambda s: s.lower(),
    )

    for book in book_dirs:
        book_dir = os.path.join(BOOKS, book)
        json_files = []
        other_files = []
        for dirpath, _, filenames in os.walk(book_dir):
            for fn in filenames:
                full = os.path.join(dirpath, fn)
                if fn.lower().endswith(".json"):
                    json_files.append(full)
                else:
                    other_files.append(full)
        json_files.sort()

        title = author = schema = ""
        surah_nums = set()
        surah_names = set()
        first_parsed = None
        book_errors = []
        for idx, path in enumerate(json_files):
            try:
                with open(path, "r", encoding="utf-8") as fh:
                    obj = json.load(fh)
            except Exception as exc:  # noqa: BLE001
                book_errors.append(f"{os.path.relpath(path, ROOT)}: {type(exc).__name__}: {exc}")
                continue
            if first_parsed is None:
                first_parsed = obj
                title, author, schema = json_meta(obj)
            sn = surah_from_name(os.path.basename(path))
            if sn:
                surah_nums.add(sn)
            nums, names = surahs_from_obj(obj)
            surah_nums |= nums
            surah_names |= names

        json_bytes = sum(os.path.getsize(p) for p in json_files)
        other_bytes = sum(os.path.getsize(p) for p in other_files)
        total_json_bytes += json_bytes
        total_other_bytes += other_bytes
        total_json_files += len(json_files)
        total_other_files += len(other_files)

        if not title:
            title = book
        notes = []
        if book_errors:
            notes.append(f"{len(book_errors)} parse error(s)")
        covered = len(surah_nums) if surah_nums else len(surah_names)
        if covered >= 114:
            coverage = "114/114"
        elif covered:
            coverage = f"{covered}/114"
        else:
            coverage = "n/a"
        if book == "Quran_Dictionary":
            coverage = "4 dictionaries"
        missing = compact_missing(surah_nums) if surah_nums and covered < 114 else ""
        if missing:
            notes.append(f"missing surahs {missing}")

        rows.append(
            {
                "folder": book,
                "title": title,
                "author": author,
                "schema": schema,
                "json_files": len(json_files),
                "other_files": len(other_files),
                "json_bytes": json_bytes,
                "other_bytes": other_bytes,
                "surah_coverage": coverage,
                "notes": "; ".join(notes),
            }
        )
        errors.extend(book_errors)

    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Tafsir Repository Catalog",
        "",
        f"Generated: {now}",
        "",
        f"- Books: **{len(rows)}**",
        f"- JSON files: **{total_json_files:,}** ({human(total_json_bytes)})",
        f"- Other files: **{total_other_files:,}** ({human(total_other_bytes)})",
        f"- Total size: **{human(total_json_bytes + total_other_bytes)}**",
        "",
        "| # | Folder | Title | Author | JSON | Coverage | Size | Schema |",
        "|---|--------|-------|--------|-----:|----------|-----:|--------|",
    ]
    for i, r in enumerate(rows, 1):
        title = (r["title"] or "").replace("|", "\\|")
        author = (r["author"] or "").replace("|", "\\|")
        lines.append(
            f"| {i} | `{r['folder']}` | {title} | {author} | {r['json_files']} | "
            f"{r['surah_coverage']} | {human(r['json_bytes'] + r['other_bytes'])} | {r['schema']} |"
        )
    with open(OUT_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"books={len(rows)} json_files={total_json_files} json_bytes={total_json_bytes}")
    print(f"total_size={human(total_json_bytes + total_other_bytes)}")
    if errors:
        print(f"PARSE ERRORS: {len(errors)}", file=sys.stderr)
        for err in errors[:50]:
            print("  " + err, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
