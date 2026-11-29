# Progression and editorial status

The intended experience is one sequence of increasingly demanding problems, not separate courses. Early work should exercise concrete input/output reasoning and simple state. Later work should combine interacting requirements, realistic failure modes, measurements, concurrency, and architectural trade-offs. Concepts should arise from each problem rather than determine the organization of the bank. The difficulty of a problem should reflect its reasoning demands and prerequisites, not the length of its description.

## Unified 20,000-problem progression

The unified list is ordered **Beginner → Easy → Intermediate → Advanced → Expert** with exact counts **3,000 / 4,500 / 5,500 / 4,500 / 2,500**. Within each difficulty band, problems are **domain-interleaved** (round-robin across families) so consecutive problems span different areas rather than clustering by topic. Each synthesized problem carries a complexity score (`tier + sub-tier + lens offset`) used for ordering within its band.

Synthesis uses 16 family profiles and 8 lenses per mechanism spec (build, harden, debug, audit, scale, extend, refactor, compare). Tier-to-difficulty mapping spreads each spec across bands:

- T0 (752 specs): lenses map to Beginner/Easy
- T1 (500 specs): Easy/Intermediate
- T2 (602 specs): Intermediate/Advanced
- T3 (450 specs): Advanced/Expert
- T4 (200 specs): Expert

The 67 curated problems are placed by their stated difficulty (9 Intermediate, 45 Advanced, 13 Expert) and interleaved with synthesized problems in the same band.

## Coverage

- **Markdown `00001`–`10000`**: 59 areas, 360 artifacts — covered by `m01`–`m25`
- **Curated `10001`–`10067`**: 67 verbatim specifications — preserved in `tools/gym_data/preserved_curated.json`
- **PDF `20,000` entries**: 25 domains, 250 capabilities, 100 contexts — covered by `m11`–`m25` (1,500 specs)

## Verification boundary

`tools/catalog.py` checks headings, field presence, ID continuity/order, difficulty labels, and catalog agreement. It does not assess whether a problem is meaningful, self-contained, distinct, realistically solvable in Python, well graded, or spoiler-free. A complete release also requires a full content audit, a defensible progression review, and a verified complete PDF if supported.
