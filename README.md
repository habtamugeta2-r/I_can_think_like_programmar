# Software Engineering Gym

An in-progress collection of Python-solvable software engineering challenges, organized by a single sequence of IDs. The Markdown in [`problems/`](problems/README.md) is the canonical source; the [JSONL](catalog/problems.jsonl) and [CSV](catalog/problems.csv) catalogs provide searchable metadata. There are no supplied solutions.

## Current status and limitations

The repository currently contains **10,067 problem entries, not 20,000**. IDs 10068–20000 are missing. The inherited entries 00001–10000 have not been established to meet the requested quality standard: representative inspection found generic requirements and underspecified scenarios, and some difficulty labels are not credible for their subject matter. For example, problem 00003 asks for a bug diagnosis without providing the failing implementation or an actual failing scenario. The entries should not be treated as a verified, independent curriculum until individually revised. Problems 10001–10067 are newly specified challenges, but the complete collection still needs substantial content and editorial review. No verified complete PDF export of the Markdown collection is available.

## Uploaded document

The user-provided [20,000 developer problems PDF](uploads/20_000_developer_problems-1.pdf) is included as a separate reference. Its contents and completeness have not been verified against the canonical Markdown collection; it is not a generated export of that collection.

## Navigation and practice

Browse the [range index](problems/README.md), or search the catalog by title, difficulty, or concepts. Each catalog entry identifies its Markdown file and heading anchor. Treat difficulty as an approximate label, particularly for inherited entries. Work independently: define examples, implement a solution in Python where appropriate, and check it against the stated requirements and acceptance criteria. Record assumptions where a prompt leaves room for judgment; avoid relying on AI to perform the reasoning.

The [progression notes](PROGRESSION.md) describe the intended direction and known gaps. Run `python tools/catalog.py` to compare the catalog with the Markdown and check IDs and required fields. The command exits nonzero while the collection is incomplete. After editing Markdown, run `python tools/catalog.py --write` to regenerate both catalog files, then run the check again. These checks cannot establish problem quality, uniqueness, or freedom from spoilers.
