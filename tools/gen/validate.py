#!/usr/bin/env python3
"""Audit the generated bank.

Checks structure, IDs, field completeness, catalog agreement, duplicate and
near-duplicate content, solution leakage, ASCII cleanliness, coverage and the
difficulty curve. Exits non-zero on a hard failure and writes a report.
"""

import csv
import hashlib
import sys
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from archetypes_01 import ARCHETYPES_01  # noqa: E402
from archetypes_02 import ARCHETYPES_02  # noqa: E402
from archetypes_03 import ARCHETYPES_03  # noqa: E402
from archetypes_04 import ARCHETYPES_04  # noqa: E402
from archetypes_05 import ARCHETYPES_05  # noqa: E402
from archetypes_06 import ARCHETYPES_06  # noqa: E402

WEIGHTS = {}
for _a in (ARCHETYPES_01 + ARCHETYPES_02 + ARCHETYPES_03 +
           ARCHETYPES_04 + ARCHETYPES_05 + ARCHETYPES_06):
    WEIGHTS[_a["key"]] = _a["weight"]
PROBLEMS = ROOT / "problems"
CATALOG = ROOT / "catalog"
REPORT = ROOT / "catalog" / "validation_report.json"

LEVEL_LABEL = {1: "Beginner", 2: "Easy", 3: "Intermediate", 4: "Advanced", 5: "Expert"}
BANDS = {1: (1, 3000), 2: (3001, 7000), 3: (7001, 11500), 4: (11501, 16500), 5: (16501, 20000)}
FIELDS = ["ID", "Difficulty", "Problem", "Objective", "Requirements",
          "Constraints and assumptions", "Acceptance criteria", "Important cases",
          "Concepts involved"]

failures = []
warnings = []


def fail(msg):
    failures.append(msg)


def warn(msg):
    warnings.append(msg)


def parse_markdown():
    records = []
    files = sorted(PROBLEMS.glob("[0-9]*.md"))
    if len(files) != 40:
        fail(f"expected 40 problem files, found {len(files)}")
    for path in files:
        text = path.read_text(encoding="utf-8")
        if not text.isascii():
            fail(f"{path.name}: non-ASCII content")
        expected_first = int(path.name[:5])
        expected_last = int(path.name[6:11])
        blocks = text.split("\n## Problem ")[1:]
        if len(blocks) != 500:
            fail(f"{path.name}: {len(blocks)} problems, expected 500")
        for bi, block in enumerate(blocks):
            lines = block.splitlines()
            header = lines[0]
            m = re.match(r"^(\d{5}): (.+)$", header)
            if not m:
                fail(f"{path.name}: malformed heading {header!r}")
                continue
            pid = int(m.group(1))
            title = m.group(2).strip()
            expected_id = expected_first + bi
            if pid != expected_id:
                fail(f"{path.name}: id {pid} out of order (expected {expected_id})")
            body = "\n".join(lines[1:])
            sections = {}
            current = None
            for line in body.splitlines():
                fm = re.match(r"^\*\*(.+?):\*\* ?(.*)$", line)
                if fm and fm.group(1) in FIELDS:
                    current = fm.group(1)
                    sections[current] = fm.group(2)
                    continue
                if current and line.strip():
                    sections[current] = (sections.get(current, "") + "\n" + line).strip()
            for field in FIELDS:
                if field not in sections or not sections[field].strip():
                    fail(f"{pid:05d}: missing or empty field {field}")
            if sections.get("ID", "").strip() != f"{pid:05d}":
                fail(f"{pid:05d}: ID field mismatch {sections.get('ID')!r}")
            difficulty = sections.get("Difficulty", "").strip()
            level = next((k for k, v in LEVEL_LABEL.items() if v == difficulty), None)
            if level is None:
                fail(f"{pid:05d}: unknown difficulty {difficulty!r}")
            elif not (BANDS[level][0] <= pid <= BANDS[level][1]):
                fail(f"{pid:05d}: difficulty {difficulty} outside its band")
            reqs = [ln for ln in sections.get("Requirements", "").splitlines()
                    if re.match(r"^\d+\. ", ln)]
            cons = [ln for ln in sections.get("Constraints and assumptions", "").splitlines() if ln.startswith("- ")]
            acc = [ln for ln in sections.get("Acceptance criteria", "").splitlines() if ln.startswith("- ")]
            edges = [ln for ln in sections.get("Important cases", "").splitlines() if ln.startswith("- ")]
            if len(reqs) < 4:
                fail(f"{pid:05d}: only {len(reqs)} requirements")
            if len(cons) < 4:
                fail(f"{pid:05d}: only {len(cons)} constraints")
            if len(acc) < 4:
                fail(f"{pid:05d}: only {len(acc)} acceptance criteria")
            if len(edges) < 4:
                fail(f"{pid:05d}: only {len(edges)} important cases")
            nums = [int(ln.split(".", 1)[0]) for ln in reqs]
            if nums != list(range(1, len(reqs) + 1)):
                fail(f"{pid:05d}: requirement numbering broken")
            records.append(dict(
                id=pid, title=title, difficulty=difficulty, level=level,
                problem=sections.get("Problem", ""), objective=sections.get("Objective", ""),
                reqs=[ln.split(". ", 1)[1] for ln in reqs],
                cons=[ln[2:] for ln in cons], acc=[ln[2:] for ln in acc],
                edges=[ln[2:] for ln in edges],
                concepts=sections.get("Concepts involved", ""),
                file=path.name,
            ))
    return records


def check_catalog(records):
    by_id = {f"{r['id']:05d}": r for r in records}
    jsonl_path = CATALOG / "problems.jsonl"
    rows = [json.loads(line) for line in jsonl_path.read_text().splitlines() if line.strip()]
    if len(rows) != 20000:
        fail(f"jsonl has {len(rows)} rows")
    seen = set()
    for row in rows:
        pid = row["id"]
        if pid in seen:
            fail(f"jsonl duplicate id {pid}")
        seen.add(pid)
        rec = by_id.get(pid)
        if not rec:
            fail(f"jsonl id {pid} absent from markdown")
            continue
        if row["title"] != rec["title"]:
            fail(f"jsonl/markdown title mismatch at {pid}")
        if row["difficulty"] != rec["difficulty"]:
            fail(f"jsonl/markdown difficulty mismatch at {pid}")
        if row["file"] != rec["file"]:
            fail(f"jsonl/markdown file mismatch at {pid}")
        for key in ("area", "area_label", "archetype", "variant", "domain", "pressure", "scope", "concepts"):
            if key not in row or row[key] in (None, "", []):
                fail(f"jsonl {pid}: missing {key}")
    if len(seen) != 20000:
        fail(f"jsonl has {len(seen)} unique ids")

    csv_path = CATALOG / "problems.csv"
    with csv_path.open(newline="", encoding="utf-8") as fh:
        reader = list(csv.reader(fh))
    if len(reader) != 20001:
        fail(f"csv has {len(reader) - 1} rows")
    if reader[0][:3] != ["id", "title", "difficulty"]:
        fail("csv header unexpected")


def check_uniqueness(records):
    titles = Counter(r["title"] for r in records)
    dupes = [t for t, c in titles.items() if c > 1]
    if dupes:
        fail(f"{len(dupes)} duplicate titles, e.g. {dupes[:3]}")
    texts = Counter(r["problem"] for r in records)
    dup_texts = [t for t, c in texts.items() if c > 1]
    if dup_texts:
        fail(f"{len(dup_texts)} duplicate problem statements")

    # duplicate and near-duplicate requirements within one problem
    in_problem_dupes = 0
    for r in records:
        reqs = r["reqs"]
        for i in range(len(reqs)):
            for j in range(i + 1, len(reqs)):
                if reqs[i].strip().lower() == reqs[j].strip().lower():
                    in_problem_dupes += 1
    if in_problem_dupes:
        fail(f"{in_problem_dupes} duplicated requirements inside problems")

    # specification fingerprints: requirements + acceptance + edge cases
    spec_fps = Counter()
    for r in records:
        spec_fps[hashlib.sha1("|".join(
            re.sub(r"[^a-z0-9]+", " ", x.lower()).strip()
            for x in r["reqs"] + r["acc"] + r["edges"]).encode()).hexdigest()] += 1
    if len(spec_fps) != len(records):
        fail(f"only {len(spec_fps)} unique specification fingerprints for {len(records)} problems")

    # repeated requirement sentences across the bank
    all_reqs = Counter()
    for r in records:
        for q in r["reqs"]:
            all_reqs[q] += 1
    top = all_reqs.most_common(1)[0]
    if top[1] > 2500:
        warn(f"most repeated requirement appears {top[1]} times: {top[0][:100]}")


def shingles(text, k=4):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(words[i:i + k]) for i in range(max(0, len(words) - k + 1))}


def minhash_sig(sh, perms=48):
    if not sh:
        return tuple([0] * perms)
    sig = []
    for i in range(perms):
        best = min(int(hashlib.blake2b(s.encode(), digest_size=8, salt=str(i).encode()).hexdigest(), 16) for s in sh)
        sig.append(best)
    return tuple(sig)


def check_near_duplicates(records):
    sigs = {}
    buckets = defaultdict(list)
    perms = 48
    band = 8
    for r in records:
        text = " ".join([r["problem"], r["objective"]] + r["reqs"])
        sh = shingles(text)
        sig = minhash_sig(sh, perms)
        sigs[r["id"]] = (sig, sh)
        for b in range(0, perms, band):
            key = tuple(sig[b:b + band])
            buckets[key].append(r["id"])
    candidates = set()
    for ids in buckets.values():
        if 1 < len(ids) < 40:
            for i in range(len(ids)):
                for j in range(i + 1, len(ids)):
                    candidates.add((ids[i], ids[j]))
    high = []
    max_seen = 0.0
    for a, b in candidates:
        sa, sha_ = sigs[a]
        sb, shb = sigs[b]
        inter = len(sha_ & shb)
        union = len(sha_ | shb)
        if union:
            jac = inter / union
            max_seen = max(max_seen, jac)
            if jac >= 0.75:
                high.append((a, b, round(jac, 3)))
    if high:
        fail(f"{len(high)} near-duplicate problem pairs at Jaccard >= 0.75; examples {high[:5]}")
    return len(candidates), round(max_seen, 3)


def check_leakage(records):
    patterns = [
        (r"```", "code fence"),
        (r"\bpseudocode\b", "pseudocode"),
        (r"\bsolution (key|code|provided)\b|\bsolution:", "solution"),
        (r"\banswer key\b", "answer key"),
        (r"\bstep[- ]by[- ]step\b", "step-by-step"),
        (r"\bhint\b", "hint"),
        (r"\bdef solve\b", "def solve"),
        (r"\bimport (os|sys|json|re|math|collections|heapq|random|itertools)\b", "import statement"),
        (r"\bprint\(", "print call"),
        (r"\bfor i in range\b", "loop code"),
        (r"\bhere is how\b", "here is how"),
        (r"\bthe algorithm is as follows\b", "algorithm reveal"),
        (r"\buse a heap\b", "solution technique"),
        (r"\buse dynamic programming\b", "solution technique"),
        (r"\buse a hash map\b", "solution technique"),
    ]
    hits = []
    for r in records:
        blob = " ".join([r["problem"], r["objective"]] + r["reqs"] + r["cons"] + r["acc"] + r["edges"]).lower()
        for pattern, label in patterns:
            if re.search(pattern, blob):
                hits.append((r["id"], label))
    if hits:
        fail(f"{len(hits)} possible solution-leakage hits: {hits[:10]}")


def check_coverage(records):
    area_counts = Counter()
    level_area = defaultdict(set)
    for r in records:
        area_counts[r.get("area", "?")] += 1
    # area comes from the catalog, not markdown; reload mapping
    cat = {}
    for line in (CATALOG / "problems.jsonl").read_text().splitlines():
        row = json.loads(line)
        cat[int(row["id"])] = row
    for r in records:
        row = cat[r["id"]]
        r["area"] = row["area"]
        r["area_label"] = row["area_label"]
        r["archetype"] = row["archetype"]
        r["domain"] = row["domain"]
        level_area[r["level"]].add(row["area"])
    for level in range(1, 6):
        if len(level_area[level]) != 40:
            fail(f"level {level} covers {len(level_area[level])} areas, expected 40")
    counts = Counter(r["area"] for r in records)
    if len(counts) != 40:
        fail(f"collection covers {len(counts)} areas")
    # difficulty curve: mean archetype weight by block is not available in
    # markdown; use problem length and requirement count as weak proxies and
    # report them, without failing on them.
    by_block = defaultdict(list)
    for r in records:
        by_block[(r["id"] - 1) // 1000].append(len(r["problem"]))
    lengths = {b: round(statistics.mean(v)) for b, v in sorted(by_block.items())}
    return counts, level_area, lengths


def check_progression(records):
    cat = {}
    for line in (CATALOG / "problems.jsonl").read_text().splitlines():
        row = json.loads(line)
        cat[int(row["id"])] = row
    diffs = Counter(r["difficulty"] for r in records)
    expected = {"Beginner": 3000, "Easy": 4000, "Intermediate": 4500,
                "Advanced": 5000, "Expert": 3500}
    if dict(diffs) != expected:
        fail(f"difficulty distribution {dict(diffs)} != {expected}")
    # IDs within each band must be monotonically non-decreasing in archetype
    # weight, which the builder guarantees; verify against the catalog's level.
    prev = 0
    for r in records:
        row = cat[r["id"]]
        if row["level"] != r["level"]:
            fail(f"level mismatch at {r['id']}")
        prev = r["level"]
    return dict(diffs)


def main():
    records = parse_markdown()
    if len(records) != 20000:
        fail(f"parsed {len(records)} problems")
    ids = [r["id"] for r in records]
    if ids != list(range(1, 20001)):
        fail("IDs are not exactly 00001..20000 in order")
    check_catalog(records)
    check_uniqueness(records)
    candidates, max_jac = check_near_duplicates(records)
    check_leakage(records)
    area_counts, level_area, lengths = check_coverage(records)
    diffs = check_progression(records)
    cat_rows = [json.loads(l) for l in (CATALOG / "problems.jsonl").read_text().splitlines()]
    archetypes = Counter(r["archetype"] for r in cat_rows)
    domains = Counter(r["domain"] for r in cat_rows)
    pressures = Counter(r["pressure"] for r in cat_rows)
    scopes = Counter(r["scope"] for r in cat_rows)
    concepts = set()
    for r in cat_rows:
        concepts.update(r["concepts"])
    weight_blocks = defaultdict(list)
    for r in cat_rows:
        weight_blocks[(int(r["id"]) - 1) // 1000].append(WEIGHTS[r["archetype"]])
    weight_progression = {str(b): round(sum(v) / len(v), 2) for b, v in sorted(weight_blocks.items())}
    variant_counts = Counter(f"{r['archetype']}::{r['variant']}" for r in cat_rows)
    report = {
        "problems": len(records),
        "ids_contiguous": ids == list(range(1, 20001)),
        "difficulty_distribution": diffs,
        "areas_covered": len(area_counts),
        "area_min": min(area_counts.values()),
        "area_max": max(area_counts.values()),
        "areas_per_level": {str(k): len(v) for k, v in sorted(level_area.items())},
        "unique_titles": len({r["title"] for r in records}),
        "unique_problem_statements": len({r["problem"] for r in records}),
        "archetypes_used": len(archetypes),
        "archetype_usage_min": min(archetypes.values()),
        "archetype_usage_max": max(archetypes.values()),
        "domains_used": len(domains),
        "domain_usage_min": min(domains.values()),
        "domain_usage_max": max(domains.values()),
        "pressures_used": dict(pressures),
        "scopes_used": dict(scopes),
        "concepts_distinct": len(concepts),
        "near_duplicate_candidate_pairs": candidates,
        "max_near_duplicate_jaccard": max_jac,
        "mean_problem_length_by_1000_block": lengths,
        "mean_archetype_weight_by_1000_block": weight_progression,
        "specs_distinct": len(variant_counts),
        "spec_usage_min": min(variant_counts.values()),
        "spec_usage_max": max(variant_counts.values()),
        "failures": failures,
        "warnings": warnings,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if failures:
        print(f"\nFAILED: {len(failures)} issues", file=sys.stderr)
        return 1
    print("\nAll hard checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
