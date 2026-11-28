#!/usr/bin/env python3
"""Verify that the exported PDF contains the whole collection."""

import re
import sys
from pathlib import Path

from pypdf import PdfReader

path = Path(sys.argv[1] if len(sys.argv) > 1 else "exports/software-engineering-gym.pdf")
reader = PdfReader(str(path))
pages = len(reader.pages)
failures = []

if pages < 6000:
    failures.append(f"only {pages} pages; expected at least 6000 for 20,000 problems")

def count_outline(items):
    total = 0
    for item in items:
        if isinstance(item, list):
            total += count_outline(item)
        else:
            total += 1
    return total

outline_entries = count_outline(reader.outline)
if outline_entries < 41:
    failures.append(f"outline has {outline_entries} entries; expected cover sections plus 40 ranges")

sample_indices = sorted(set([0, 1, 2, 3, 10, pages // 4, pages // 2, 3 * pages // 4,
                             pages - 5, pages - 4, pages - 3, pages - 2, pages - 1]))
ids_seen = []
empty_pages = 0
for idx in sample_indices:
    if idx < 0 or idx >= pages:
        continue
    text = reader.pages[idx].extract_text() or ""
    if len(text.strip()) < 80:
        empty_pages += 1
    ids_seen += [int(x) for x in re.findall(r"Problem (\d{5})", text)]

if empty_pages:
    failures.append(f"{empty_pages} sampled pages have almost no text")

# first content page must contain 00001 and last pages must contain 20000
first_text = "".join((reader.pages[i].extract_text() or "") for i in range(min(6, pages)))
last_text = "".join((reader.pages[i].extract_text() or "") for i in range(max(0, pages - 6), pages))
if "Problem 00001" not in first_text:
    failures.append("first problem 00001 not found near the start")
if "Problem 20000" not in last_text:
    failures.append("last problem 20000 not found near the end")
if ids_seen != sorted(ids_seen):
    failures.append(f"sampled problem IDs are not increasing: {ids_seen}")

size_mb = path.stat().st_size / 1e6
print(f"PDF: {path}")
print(f"pages={pages} size={size_mb:.1f} MB outline_entries={outline_entries}")
print(f"sampled_ids={ids_seen[:8]} ... {ids_seen[-4:]}")
if failures:
    print("FAILURES:")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("PDF verification passed.")
