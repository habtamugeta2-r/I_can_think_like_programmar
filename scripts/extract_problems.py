#!/usr/bin/env python3
"""Extract the challenge catalog from the supplied 20,000-problem PDF.

Usage:
    python scripts/extract_problems.py path/to/20_000_developer_problems-1.pdf

Requires pypdf (see requirements-dev.txt). The generated JSON is consumed by
both the browser app and the dataset integrity tests.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from pypdf import PdfReader

PAGE_HEADER = re.compile(r"^20,000 Software Development Problems Page \d+$")
BAND_HEADING = re.compile(r"^Band \d{2}: ")
PROBLEM_HEADING = re.compile(r"^(\d{5})\.\s*(.*?)\s*$")
BAND_DESCRIPTION = re.compile(r"^(\d{2})\.\s+(.+?)\s+-\s+(.*)$")
EXPECTED_PROBLEMS = 20_000
EXPECTED_BANDS = 20


def extract_bands(reader: PdfReader) -> list[dict[str, Any]]:
    """Read the 20 difficulty-band definitions from page three."""
    if len(reader.pages) < 3:
        raise ValueError("The source PDF is missing its difficulty-band page (page 3).")

    bands: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None

    for raw_line in (reader.pages[2].extract_text() or "").splitlines():
        line = raw_line.strip()
        match = BAND_DESCRIPTION.match(line)
        if match:
            if current is not None:
                current["description"] = " ".join(current.pop("_description_parts"))
                bands.append(current)
            current = {
                "id": int(match.group(1)),
                "name": match.group(2),
                "_description_parts": [match.group(3)],
            }
        elif current is not None and line and not PAGE_HEADER.match(line) and line != "Difficulty bands":
            current["_description_parts"].append(line)

    if current is not None:
        current["description"] = " ".join(current.pop("_description_parts"))
        bands.append(current)

    if len(bands) != EXPECTED_BANDS:
        raise ValueError(f"Expected {EXPECTED_BANDS} difficulty bands, found {len(bands)}.")

    for band in bands:
        band["firstId"] = (band["id"] - 1) * 1_000 + 1
        band["lastId"] = band["id"] * 1_000

    return bands


def _finish_problem(problem: dict[str, Any] | None) -> dict[str, Any] | None:
    if problem is None:
        return None

    lines = problem.pop("_lines")
    if len(lines) < 2:
        raise ValueError(f"Problem {problem['id']:05d} is missing its description or category.")

    problem["category"] = lines[-1]
    problem["description"] = " ".join(lines[:-1])
    return problem


def extract_problems(reader: PdfReader, bands: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extract problem records while dropping repeated page/band furniture."""
    problems: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    skip_band_intro = False
    band_names = {band["id"]: band["name"] for band in bands}

    for page_number, page in enumerate(reader.pages, start=1):
        for raw_line in (page.extract_text() or "").splitlines():
            line = raw_line.strip()
            if not line:
                continue

            heading_match = PROBLEM_HEADING.match(line)
            if heading_match:
                finished = _finish_problem(current)
                if finished is not None:
                    problems.append(finished)

                problem_id = int(heading_match.group(1))
                header = heading_match.group(2)
                match = re.fullmatch(r"(.+?) \(([^()]*)\)", header)
                if match is None:
                    raise ValueError(f"Could not parse problem heading {problem_id:05d}: {header!r}")

                title_and_system, band_name = match.groups()
                if " - " not in title_and_system:
                    raise ValueError(f"Problem {problem_id:05d} has no title/system separator.")
                title, system = title_and_system.split(" - ", maxsplit=1)
                band_id = (problem_id - 1) // 1_000 + 1
                if band_names.get(band_id) != band_name:
                    raise ValueError(
                        f"Problem {problem_id:05d} says {band_name!r}; expected {band_names.get(band_id)!r}."
                    )

                current = {
                    "id": problem_id,
                    "band": band_id,
                    "title": title,
                    "system": system,
                    "category": "",
                    "description": "",
                    "page": page_number,
                    "_lines": [],
                }
                skip_band_intro = False
                continue

            if BAND_HEADING.match(line):
                # Each new band starts with repeated prose that would otherwise
                # look like the tail of the preceding problem at a page break.
                skip_band_intro = True
                continue
            if PAGE_HEADER.match(line) or skip_band_intro:
                continue
            if current is not None:
                current["_lines"].append(line)

    finished = _finish_problem(current)
    if finished is not None:
        problems.append(finished)

    if len(problems) != EXPECTED_PROBLEMS:
        raise ValueError(f"Expected {EXPECTED_PROBLEMS} problems, found {len(problems)}.")

    expected_ids = list(range(1, EXPECTED_PROBLEMS + 1))
    actual_ids = [problem["id"] for problem in problems]
    if actual_ids != expected_ids:
        raise ValueError("Problem IDs are missing, duplicated, or out of order.")

    categories = {problem["category"] for problem in problems}
    if len(categories) < 2 or any(not category for category in categories):
        raise ValueError("The extracted categories are missing or incomplete.")

    return problems


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="Path to the source PDF")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("public/data"),
        help="Directory for problems.json and bands.json (default: public/data)",
    )
    args = parser.parse_args()

    if not args.pdf.is_file():
        parser.error(f"PDF not found: {args.pdf}")

    reader = PdfReader(str(args.pdf))
    bands = extract_bands(reader)
    problems = extract_problems(reader, bands)
    write_json(args.output_dir / "bands.json", bands)
    write_json(args.output_dir / "problems.json", problems)

    categories = {problem["category"] for problem in problems}
    print(
        f"Extracted {len(problems):,} problems across {len(bands)} difficulty bands "
        f"and {len(categories)} categories from {len(reader.pages):,} PDF pages."
    )
    print(f"Wrote catalog files to {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
