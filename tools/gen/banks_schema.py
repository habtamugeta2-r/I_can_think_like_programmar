"""Schema helper for archetype definitions."""


def A(key, area, level, kind, artifact, focus, variants, reqs, edges,
      concepts, metric, constraint, weight):
    """Define one challenge archetype.

    artifact: noun phrase with indefinite article, e.g. "a rate limiter".
    focus: verb phrase continuing "that ...", e.g. "admits requests fairly".
    variants: five (label, tail, edge) triples; tail completes
        "The specific focus is <label>: <tail>".
    """
    if len(variants) != 5:
        raise ValueError(f"{key}: expected 5 variants, got {len(variants)}")
    return dict(
        key=key,
        area=area,
        level=level,
        kind=kind,
        artifact=artifact,
        focus=focus,
        variants=variants,
        reqs=reqs,
        edges=edges,
        concepts=concepts,
        metric=metric,
        constraint=constraint,
        weight=weight,
    )
