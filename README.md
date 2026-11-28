# Software Engineering Gym

A complete bank of **20,000 programming and software engineering problems**, ordered as one continuous progression from first exercises to expert-level engineering. Every problem is specified for independent work in **Python**, and **no solutions are included**.

The purpose is not to teach syntax or to walk through implementations. It is to give you a long, varied supply of concrete problems that force you to reason about requirements, design, data, failure, performance, security and trade-offs until those habits become automatic.

---

## What is here

| Path | Contents |
| --- | --- |
| `problems/00001-00500.md` ... `problems/19501-20000.md` | The canonical human-readable bank: 40 files of 500 consecutive problems |
| `catalog/problems.jsonl` | One machine-readable record per problem (metadata, concepts, location) |
| `catalog/problems.csv` | The same catalog as CSV for spreadsheets and quick filtering |
| `catalog/validation_report.json` | Results of the automated audit of the full collection |
| `exports/software-engineering-gym.pdf` | The complete collection as a paginated PDF |
| `PROGRESSION.md` | How difficulty is built and how to move through the sequence |
| `problems/README.md` | Index of problem files by ID range |
| `tools/gen/` | The generator, banks, validator and PDF renderer used to build and audit the bank |

**Scale of the collection**

- 20,000 problems, IDs `00001` to `20000`, each appearing exactly once.
- 5 difficulty levels: Beginner (00001-03000), Easy (03001-07000), Intermediate (07001-11500), Advanced (11501-16500), Expert (16501-20000).
- 40 subject areas, every one represented in every difficulty band.
- 200 challenge archetypes, each with 5 behavioural variants.
- 121 real-world settings and 16 engineering pressures, plus 12 cross-cutting operating modes.
- 20,000 distinct titles, problem statements and requirement sets; 789 distinct concepts.

---

## How to use the gym

1. **Work in ID order.** The sequence is the curriculum. Early problems build the habits that later ones assume: exact specification, boundary handling, reproducibility and honest error reporting.
2. **Read the acceptance criteria before coding.** They define what "done" means. If you cannot verify your work against them, the problem is not finished.
3. **Implement in Python.** Use the standard library unless a problem explicitly permits more. The stated environment in each problem is part of the constraint, not decoration.
4. **Write tests of your own.** Most problems require them explicitly. Where they do not, the acceptance criteria imply them.
5. **Keep a decision log.** Record what you tried, what failed, and why you chose the design you chose. Engineering judgment is the skill being trained.
6. **Do not move on when the tests pass but the acceptance criteria are unmet.** Performance, failure behavior, compatibility and explainability are part of the problem.
7. **Revisit problems later.** A problem solved at Intermediate level is a different problem when you must also make it operable, observable and secure.

There are no answer keys, hints, walkthroughs, reference implementations or solution sketches anywhere in this repository. Acceptance criteria describe observable behavior, never implementation steps.

Suggested rhythm: one problem per session for the harder bands, two or three for the early bands. Finish each with a short written note: what the hard part was, what you would change, and what evidence shows the work meets the criteria.

---

## How problems are organized

Problems are **not** grouped into chapters such as "loops", "data structures" or "databases". They are grouped by position in a single difficulty sequence, and each problem introduces whatever concepts it needs. A typical problem combines several areas at once: for example, a storage-format decision inside a migration, protected by an audit trail, under a latency budget.

Each problem contains:

- **ID** - stable identifier from 00001 to 20000.
- **Title** - specific to the setting and the behavioural focus.
- **Difficulty** - Beginner, Easy, Intermediate, Advanced or Expert.
- **Problem** - the situation, why it matters and what makes it hard.
- **Objective** - what you must build, investigate, design or improve.
- **Requirements** - observable obligations, not implementation instructions.
- **Constraints and assumptions** - environment, scale, data and failure conditions.
- **Acceptance criteria** - how you can objectively decide whether the work is complete.
- **Important cases** - edge cases, failure modes and unusual conditions to handle.
- **Concepts involved** - supporting metadata, not a lesson.

The bank deliberately interleaves all 40 areas in every band, so you meet databases, concurrency, accessibility, compilers, distributed systems and product reasoning throughout the progression rather than in isolated blocks.

---

## Subject coverage

The 40 areas are:

accessibility and inclusive UX; algorithms and complexity; applied cryptography; backend services and APIs; cloud infrastructure and automation; compilers and program transformation; concurrency and synchronization; data representation and serialization; data science and statistics; databases and data modeling; debugging and failure diagnosis; discrete mathematics and logic; distributed systems and coordination; DevOps and delivery; embedded and real-time systems; formal methods and invariants; frontend and interaction logic; graphics, geometry and simulation; language design and parsing; legacy systems and migration; machine learning; messaging and event-driven architecture; mobile and cross-platform logic; networking and protocols; operating systems and files; performance engineering; privacy and data protection; product and requirements engineering; programming logic and decomposition; programming paradigms; refactoring and code quality; reliability and observability; search and information retrieval; security engineering; software design and architecture; storage engines and file formats; system design and scalability; testing and verification; text, Unicode and localization; and data structures.

Every problem is solvable in Python. Where a subject normally depends on a browser, mobile SDK, cloud account or hardware, the problem targets the underlying logic, simulation, protocol or architecture instead of the platform.

---

## A note on composition and distinctness

The bank is generated from a curated content model rather than written as 20,000 unrelated essays. Each problem is assembled from:

- an **archetype** - the engineering challenge (for example, a bounded cache, a migration, an authorization bypass, a consensus-backed configuration service);
- one of five **behavioural variants** per archetype, which changes the contract being tested;
- a **domain** supplying concrete entities, failure symptoms and operational pressure;
- a **difficulty band** controlling scale and interaction complexity;
- an **engineering pressure** (multi-tenancy, auditability, partial failure, cost and so on) where the level allows it;
- a **scope pack** (incremental operation, dual interface, strict rejection and similar) that changes the deliverable's obligations;
- subject-area and kind-specific requirements, acceptance checks and edge cases.

Every problem therefore has a unique title, statement and requirement set, verified by the audit. But the same archetype does recur across domains, constraints and modes: a cache problem appears in several settings and variants. This is deliberate. Deliberate practice requires meeting the same class of problem under different constraints; it is not useful to pretend that 20,000 problems are 20,000 unrelated ideas. What changes between recurrences is the domain's rules, the variant's contract, the operating pressure and the evidence required.

If you want a specific slice, filter the catalog by `area`, `difficulty`, `archetype`, `variant`, `domain`, `pressure` or `scope`. If you want breadth, follow the IDs.

---

## Catalog

`catalog/problems.jsonl` has one JSON object per line:

```json
{"id": "00001", "title": "...", "difficulty": "Beginner", "level": 1,
 "area": "embedded", "area_label": "Embedded, hardware interaction and real-time systems",
 "archetype": "button_debouncer", "variant": "bounce windows",
 "domain": "wildfire response agency", "pressure": "none", "scope": "strict_mode",
 "concepts": ["debouncing", "state machines", "timing", "event generation", "testable clocks"],
 "file": "00001-00500.md"}
```

`problems.csv` carries the same fields; `concepts` is joined with `; `.

Useful one-liners:

```bash
# all Expert problems about distributed systems
python3 -c "import json;[print(r['id'], r['title']) for r in map(json.loads, open('catalog/problems.jsonl')) if r['area']=='distributed' and r['difficulty']=='Expert']"

# all problems involving consensus, by concept
grep -i consensus catalog/problems.jsonl | head
```

---

## Quality assurance

The collection is audited by `tools/gen/validate.py`, which parses every Markdown file back into records and checks, among other things:

- exactly 20,000 problems with IDs 00001-20000 present once and in order;
- exactly 500 problems per file, with matching ranges;
- every required field present and non-empty, with valid requirement numbering;
- difficulty labels consistent with the ID bands;
- 20,000 unique titles and 20,000 unique problem statements;
- no duplicated requirement inside a problem;
- Markdown, JSONL and CSV agreeing on ID, title, difficulty and file;
- all 40 areas present in all 5 bands;
- no solution leakage (code fences, pseudocode, solution keys, implementation recipes);
- ASCII-clean, portable text;
- near-duplicate detection over the full collection (word-shingle Jaccard, reported maximum);
- a PDF export that contains the whole bank (page count, outline, first and last problems, sampled page text and increasing IDs).

Run it yourself:

```bash
python3 tools/gen/validate.py
```

The current report is in `catalog/validation_report.json`.

**Honest limitation:** automated checks verify structure, uniqueness, coverage and the absence of solution material. They cannot prove that every problem is pedagogically ideal. The bank was also reviewed by sampling across the beginning, middle and end of each band for grammar, specificity, coherence and solvability in Python. If you find a weak problem, treat that as a signal to tighten your own specification rather than as a defect in your work.

---

## Reproducing the bank

```bash
cd tools/gen
python3 build.py        # regenerates problems/, catalog/problems.jsonl and catalog/problems.csv
python3 validate.py     # audits the result
python3 render_pdf.py   # rebuilds exports/software-engineering-gym.pdf
python3 verify_pdf.py   # checks the exported PDF against the bank
```

The build is deterministic. `pip install fpdf2 pypdf` is needed only for the PDF steps.

---

## The point

You do not need another tutorial. You need a large number of real problems, each with enough context to matter, enough constraints to force decisions, and enough acceptance criteria to tell you the truth about your work.

Work the sequence. Keep the notes. Repeat the hard ones. That is the gym.
