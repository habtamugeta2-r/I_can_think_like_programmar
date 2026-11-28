# Generator and audit tooling

This directory contains the content model and build pipeline for the 20,000-problem bank.

## Layout

| File | Purpose |
| --- | --- |
| `banks_areas_a.py`, `banks_areas_b.py` | 40 subject areas with environment notes, area requirements, acceptance checks and edge cases |
| `banks_core.py` | Ten challenge kinds (implement, design, diagnose, refactor, migrate, performance, secure, test, simulate, operate), narrative frames, engineering pressures and difficulty scales |
| `banks_domains.py` | 121 settings with entities, pressures, failure symptoms and data cadence |
| `scope_packs.py` | 12 cross-cutting operating modes (incremental, resumable, strict, dual interface, ...) |
| `archetypes_01.py` ... `archetypes_06.py` | 200 challenge archetypes, five behavioural variants each |
| `build.py` | Assembles, deduplicates, orders and writes the bank and catalogs |
| `validate.py` | Re-parses the Markdown and audits structure, uniqueness, coverage, leakage and catalog agreement |
| `render_pdf.py` | Renders the full collection to PDF from the canonical Markdown |
| `verify_pdf.py` | Checks the PDF's page count, outline, sampled text and first/last problems |

## Rebuild

```bash
python3 build.py        # deterministic; writes problems/ and catalog/
python3 validate.py     # writes catalog/validation_report.json; non-zero exit on hard failure
python3 render_pdf.py   # writes exports/software-engineering-gym.pdf
python3 verify_pdf.py   # verifies the export
```

PDF dependencies: `pip install fpdf2 pypdf`.

## Guarantees enforced by the builder

- Exactly 20,000 problems, contiguous IDs within the five difficulty bands.
- A unique title, problem statement and specification fingerprint for every problem.
- Every (archetype, variant, domain, pressure) combination used at most once.
- All 40 areas represented in every band; every archetype used within a bounded range.
- Deterministic output: the same content model produces the same bank.

## Extending the bank

To add a challenge family, create an `A(...)` entry with five variants in an `archetypes_*.py` file, then rerun `build.py`. Keep requirements behavioral: state what must be observable, never how to implement it. Add new domains or pressures in their bank files. Any change to the number of problems requires updating `LEVELS` band sizes and the documentation; the validator will fail if counts, IDs or catalog rows disagree.
