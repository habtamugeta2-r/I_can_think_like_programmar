#!/usr/bin/env python3
"""Index Markdown challenges and check structural completeness (not pedagogy)."""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ('ID', 'Difficulty', 'Problem', 'Objective', 'Requirements',
          'Constraints and assumptions', 'Acceptance criteria', 'Important cases', 'Concepts involved')
HEADER = re.compile(r'^## Problem (\d{5}): (.+)$', re.M)
FIELD = re.compile(r'^\*\*([^*]+):\*\*\s*', re.M)


def collect():
    rows, errors = [], []
    for path in sorted((ROOT / 'problems').glob('[0-9]*.md')):
        text = path.read_text(encoding='utf-8')
        matches = list(HEADER.finditer(text))
        for index, match in enumerate(matches):
            block = text[match.end():matches[index + 1].start() if index + 1 < len(matches) else len(text)]
            fields = list(FIELD.finditer(block))
            values = {}
            for pos, field in enumerate(fields):
                name = field.group(1)
                if name in values:
                    errors.append(f'{path.name} {match.group(1)}: repeated {name}')
                values[name] = block[field.end():fields[pos + 1].start() if pos + 1 < len(fields) else len(block)].strip().removesuffix('---').strip()
            missing = [f for f in FIELDS if not values.get(f)]
            if missing:
                errors.append(f'{path.name} {match.group(1)}: missing {missing}')
            if values.get('ID') != match.group(1):
                errors.append(f'{path.name} {match.group(1)}: ID field mismatch')
            if values.get('Difficulty') not in ('Beginner', 'Easy', 'Intermediate', 'Advanced', 'Expert'):
                errors.append(f'{path.name} {match.group(1)}: invalid difficulty')
            rows.append({'id': match.group(1), 'title': match.group(2),
                         'difficulty': values.get('Difficulty', ''),
                         'concepts': values.get('Concepts involved', ''),
                         'file': str(path.relative_to(ROOT)),
                         'anchor': 'problem-' + match.group(1) + '-' + re.sub(r'[^a-z0-9 _-]', '', match.group(2).lower()).replace(' ', '-')})
    return rows, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='regenerate catalog files')
    args = parser.parse_args()
    rows, errors = collect()
    counts = Counter(row['id'] for row in rows)
    expected = {f'{n:05}' for n in range(1, 20001)}
    missing = sorted(expected - counts.keys())
    extra = sorted(counts.keys() - expected)
    duplicates = sorted(k for k, v in counts.items() if v > 1)
    ordered = [r['id'] for r in rows] == sorted(r['id'] for r in rows)
    if args.write:
        (ROOT / 'catalog').mkdir(exist_ok=True)
        with (ROOT / 'catalog/problems.jsonl').open('w', encoding='utf-8', newline='\n') as out:
            for row in rows:
                out.write(json.dumps(row, ensure_ascii=False) + '\n')
        with (ROOT / 'catalog/problems.csv').open('w', encoding='utf-8', newline='') as out:
            writer = csv.DictWriter(out, fieldnames=['id', 'title', 'difficulty', 'concepts', 'file', 'anchor'], lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    else:
        try:
            json_rows = [json.loads(line) for line in (ROOT / 'catalog/problems.jsonl').read_text(encoding='utf-8').splitlines()]
            with (ROOT / 'catalog/problems.csv').open(encoding='utf-8', newline='') as source:
                csv_rows = list(csv.DictReader(source))
            if json_rows != rows or csv_rows != rows:
                errors.append('Catalog differs from Markdown metadata; run with --write')
        except (OSError, ValueError) as exc:
            errors.append(f'Cannot verify catalog: {exc}')
    print(f'Problems: {len(rows)}; missing IDs: {len(missing)}; duplicates: {len(duplicates)}; out-of-range IDs: {len(extra)}; ordered: {ordered}')
    print('Difficulty counts:', dict(Counter(r['difficulty'] for r in rows)))
    if missing:
        print(f'Missing range endpoints: {missing[0]} through {missing[-1]}')
    for error in errors[:20]:
        print('ERROR:', error)
    print('Structural checks only: specificity, distinctness, difficulty, coverage, and absence of spoilers require manual review.')
    return int(bool(errors or missing or duplicates or extra or not ordered))


if __name__ == '__main__':
    sys.exit(main())
