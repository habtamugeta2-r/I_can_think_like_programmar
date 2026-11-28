"""Cross-cutting scope packs.

A scope pack adds one materially different operating mode to a problem
(incremental operation, dual interface, strict rejection and so on), with its
own requirement, edge case and acceptance check.
"""

SCOPE_PACKS = [
    dict(
        key="incremental",
        label="incremental operation",
        req="Process only what changed since the last successful run, with a durable record of what that was.",
        edge="A change that arrives while the previous incremental run is still finishing.",
        accept="An incremental run after a small change touches only the affected records and matches a full recomputation.",
        min_level=1,
    ),
    dict(
        key="dual_interface",
        label="library and command-line parity",
        req="Expose the same capability through a reusable library interface and a command-line entry point that agree.",
        edge="An option supplied on the command line that the library cannot express.",
        accept="The same input produces identical results through both interfaces.",
        min_level=1,
    ),
    dict(
        key="batch_stream",
        label="batch and streaming modes",
        req="Support processing a complete input and a stream of fragments with the same documented results.",
        edge="A stream that ends in the middle of a record.",
        accept="Batch and streaming modes agree on a shared fixture set.",
        min_level=2,
    ),
    dict(
        key="resumable",
        label="resumable execution",
        req="Checkpoint progress so an interrupted run resumes without repeating committed work.",
        edge="Termination between committing a result and recording the checkpoint.",
        accept="Killing the process at random points and restarting never loses or duplicates committed work.",
        min_level=2,
    ),
    dict(
        key="explain_mode",
        label="decision explanation mode",
        req="Provide a mode that explains each result in terms of the inputs and rules that produced it.",
        edge="An explanation requested for a result produced by a fallback path.",
        accept="Every explained result can be re-derived by a reviewer from its explanation alone.",
        min_level=1,
    ),
    dict(
        key="strict_mode",
        label="strict rejection",
        req="Offer a strict mode that rejects anything not explicitly allowed instead of repairing it silently.",
        edge="Input that is repairable but ambiguous.",
        accept="Strict mode rejects each documented anomaly class with a distinct message.",
        min_level=1,
    ),
    dict(
        key="dry_run",
        label="plan and dry run",
        req="Provide a dry-run mode that reports the exact effects an operation would have without performing them.",
        edge="A plan computed while the underlying data changes.",
        accept="The dry-run report matches the changes an actual run applies.",
        min_level=1,
    ),
    dict(
        key="backfill",
        label="historical backfill",
        req="Support reprocessing historical data without disturbing live traffic or producing duplicates.",
        edge="A backfill overlapping the live time range.",
        accept="Backfilling a historical window leaves live results unchanged and produces no duplicates.",
        min_level=3,
    ),
    dict(
        key="multi_version",
        label="mixed-version data",
        req="Read and write both the old and the new representations during the documented transition.",
        edge="A record written by a newer version that the current code does not fully understand.",
        accept="The same build handles fixtures from both representations.",
        min_level=2,
    ),
    dict(
        key="portable_export",
        label="portable export and import",
        req="Export all state to a documented portable format and restore it without loss.",
        edge="An export taken while writes are in progress.",
        accept="Export followed by import into a clean instance reproduces the original state.",
        min_level=2,
    ),
    dict(
        key="externalized_rules",
        label="externalized rules",
        req="Keep the rules in data rather than code so they can be reviewed and changed without a release.",
        edge="A rule file that is syntactically valid but semantically inconsistent.",
        accept="A rule change takes effect after reload and is validated before use.",
        min_level=2,
    ),
    dict(
        key="budgeted",
        label="budgeted execution",
        req="Stop at a documented time or step budget and report partial results with their coverage.",
        edge="A budget that expires before any result is complete.",
        accept="The run respects the budget and marks incomplete results as partial.",
        min_level=3,
    ),
]
