#!/usr/bin/env python3
"""Validate the 20,000-Challenge Gym: coverage, format, workspaces, starter files, duplicates."""
import re, sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
CH = ROOT / "challenges"
WS = ROOT / "workspace"

def main():
    errors = []
    warnings = []
    # collect batch files
    files = sorted(CH.glob("stage-*/batch-*.md"))
    print(f"batch files: {len(files)} (expected 400)")
    if len(files) != 400:
        errors.append(f"expected 400 batch files, found {len(files)}")
    # parse challenges
    pat = re.compile(r"^### (\d{5}) — (.+)$", re.M)
    ids = []
    titles = []
    domains = []
    per_id = {}
    for f in files:
        text = f.read_text(encoding="utf-8")
        for m in pat.finditer(text):
            cid = int(m.group(1))
            title = m.group(2).strip()
            ids.append(cid)
            titles.append(title)
            # extract block until next heading
            start = m.start()
            # find next heading after start
            nxt = pat.search(text, m.end())
            block = text[start:nxt.start() if nxt else len(text)]
            per_id[cid] = (f, block, title)
            # field checks
            for field in ["**Target Language:**", "**Workspace:**", "**Challenge:**", "**Acceptance Criteria (Self-Check):**", "**Engineering Concept:**"]:
                if field not in block:
                    errors.append(f"{cid:05d}: missing field {field} in {f.name}")
            has_plan = "**Planning Question:**" in block
            if cid <= 1000 and not has_plan:
                errors.append(f"{cid:05d}: missing Planning Question (required <=01000)")
            if cid > 1000 and has_plan:
                errors.append(f"{cid:05d}: Planning Question present but forbidden >01000")
            # workspace path check
            if f"`workspace/{cid:05d}/`" not in block:
                errors.append(f"{cid:05d}: workspace path mismatch")
            # vague criteria check
            if "make it efficient" in block.lower() or "ensure it works" in block.lower():
                errors.append(f"{cid:05d}: vague acceptance criteria")
    print(f"challenges parsed: {len(ids)}")
    # coverage
    expected = set(range(1, 20001))
    found = set(ids)
    missing = sorted(expected - found)
    extra = sorted(found - expected)
    dup = [k for k, v in Counter(ids).items() if v > 1]
    print(f"missing: {len(missing)} extra: {len(extra)} duplicate IDs: {len(dup)}")
    if missing:
        errors.append(f"missing IDs: {missing[:20]} ... total {len(missing)}")
    if extra:
        errors.append(f"extra IDs: {extra[:20]}")
    if dup:
        errors.append(f"duplicate IDs: {dup[:20]}")
    # duplicate titles
    tc = Counter(titles)
    dup_titles = {t: c for t, c in tc.items() if c > 1}
    print(f"unique titles: {len(tc)} / {len(titles)}; duplicate title groups: {len(dup_titles)}")
    if dup_titles:
        # show a few
        for t, c in list(dup_titles.items())[:10]:
            warnings.append(f"duplicate title x{c}: {t}")
    # workspaces
    missing_ws = []
    missing_starter = []
    for cid in range(1, 20001):
        w = WS / f"{cid:05d}"
        if not w.is_dir():
            missing_ws.append(cid)
            continue
        if not (w / "README.md").exists():
            errors.append(f"{cid:05d}: workspace README missing")
        # starter check: if block mentions "workspace contains" or "starter code" then expect a starter file beyond README
        _, block, _ = per_id.get(cid, (None, "", ""))
        if ("workspace contains" in block.lower() or "starter code" in block.lower()):
            others = [p for p in w.iterdir() if p.name != "README.md"]
            if not others:
                missing_starter.append(cid)
    print(f"missing workspaces: {len(missing_ws)} missing starter files: {len(missing_starter)}")
    if missing_ws:
        errors.append(f"missing workspaces: {missing_ws[:20]}")
    if missing_starter:
        errors.append(f"missing starter files: {missing_starter[:20]} total {len(missing_starter)}")
    # solutions check (heuristic: no "solution:" markers)
    for cid, (f, block, _) in per_id.items():
        if re.search(r"\bsolution\s*:", block, re.I):
            errors.append(f"{cid:05d}: possible solution leak")
            break
    # docs
    for doc in ["README.md", "AGENT_RULES.md", "PROGRESS.md"]:
        if not (ROOT / doc).exists():
            errors.append(f"missing doc {doc}")
    print("\n--- RESULT ---")
    if errors:
        print(f"FAIL: {len(errors)} errors")
        for e in errors[:50]:
            print("  ERROR:", e)
    else:
        print("PASS: all structural checks passed")
    if warnings:
        print(f"warnings: {len(warnings)}")
        for w in warnings[:20]:
            print("  WARN:", w)
    sys.exit(1 if errors else 0)

if __name__ == "__main__":
    main()
