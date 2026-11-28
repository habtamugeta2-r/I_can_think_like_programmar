# Catalog

Machine-readable metadata for all 20,000 problems. The problem text itself lives in `../problems/`; these files are for filtering, search, progress tracking and tooling.

## Files

- `problems.jsonl` - one JSON object per problem, 20,000 lines.
- `problems.csv` - the same fields in CSV, with `concepts` joined by `; `.
- `generation_stats.json` - distribution figures from the build.
- `validation_report.json` - results of the full audit.

## JSONL fields

| Field | Meaning |
| --- | --- |
| `id` | Zero-padded ID, `00001`-`20000` |
| `title` | Human-readable title, unique across the bank |
| `difficulty` | Beginner, Easy, Intermediate, Advanced or Expert |
| `level` | Numeric difficulty, 1-5 |
| `area` | Subject-area key, one of 40 |
| `area_label` | Human-readable subject area |
| `archetype` | Engineering challenge family |
| `variant` | Behavioural variant within the archetype |
| `domain` | Setting supplying entities, pressure and failure symptoms |
| `pressure` | Cross-cutting engineering pressure, or `none` for Beginner |
| `scope` | Cross-cutting operating mode of the deliverable |
| `concepts` | Supporting concepts the problem exercises |
| `file` | Markdown file containing the problem |

## Example queries

```python
import json

rows = [json.loads(line) for line in open("catalog/problems.jsonl")]

# Advanced database and storage problems
for r in rows:
    if r["level"] == 4 and r["area"] in {"databases", "storage"}:
        print(r["id"], r["title"])

# Every problem touching concurrency concepts
for r in rows:
    if any("concurren" in c for c in r["concepts"]):
        print(r["id"], r["title"])
```

The catalog is generated from the same records as the Markdown, and `tools/gen/validate.py` verifies that the two agree on ID, title, difficulty and file for all 20,000 entries.
