# Progression and editorial status

The intended experience is one sequence of increasingly demanding problems, not separate courses. Early work should exercise concrete input/output reasoning and simple state. Later work should combine interacting requirements, realistic failure modes, measurements, concurrency, and architectural trade-offs. Concepts should arise from each problem rather than determine the organization of the bank. The difficulty of a problem should reflect its reasoning demands and prerequisites, not the length of its description.

This intent is **not yet verified across the existing collection**. Structural inspection currently finds 2,500 Beginner, 4,000 Easy, 3,509 Intermediate, 45 Advanced, and 13 Expert labels. These labels are not evidence that individual challenges are appropriately ordered. In particular, the inherited opening includes a cryptographic debugging task labeled Beginner that does not supply the implementation to debug. Inherited problem 05001 asks for a blob-detector simulator without defining its behavior or measurable outcomes. Inherited problem 09501 calls for a behavior-preserving refactor without supplying the original behavior or implementation. Such entries need substantive editorial revision, not just metadata changes.

The 67 challenges added after the inherited bank specify concrete contracts and acceptance cases spanning state, storage, accessibility, security, concurrency and replication. They have not been proven globally distinct from all inherited entries. Their placement does not repair the earlier progression.

## Verification boundary

`tools/catalog.py` checks headings, field presence, ID continuity/order, difficulty labels, and catalog agreement. It does not assess whether a problem is meaningful, self-contained, distinct, realistically solvable in Python, well graded, or spoiler-free. A complete release also requires a full content audit, missing problems, a defensible progression review, and a verified complete PDF if supported.
