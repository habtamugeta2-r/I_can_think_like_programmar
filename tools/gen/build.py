#!/usr/bin/env python3
"""Assemble the 20,000-problem Software Engineering Gym.

The builder combines curated challenge archetypes, behavioural variants,
subject-area obligations, real-world domains, engineering pressures and scope
packs into complete, self-contained problem specifications. It enforces
uniqueness of titles, specifications and (archetype, variant, domain,
modifier) combinations, orders each difficulty band by complexity, and writes
the Markdown bank plus machine-readable catalogs.
"""

import csv
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from banks_areas_a import AREAS_A
from banks_areas_b import AREAS_B
from banks_core import (KINDS, LEVELS, MODIFIERS, SCALES, STAKES_BY_LEVEL,
                        LEADS_BY_LEVEL, ANALYSIS_COMPLICATIONS)
from banks_domains import DOMAINS
from scope_packs import SCOPE_PACKS

KIND_SCOPES = {
    "implement": {"incremental", "dual_interface", "batch_stream", "resumable", "explain_mode",
                  "strict_mode", "multi_version", "budgeted"},
    "design": {"explain_mode", "strict_mode", "dry_run", "multi_version", "externalized_rules",
               "budgeted", "dual_interface"},
    "diagnose": {"incremental", "explain_mode", "strict_mode", "resumable", "multi_version",
                 "budgeted"},
    "refactor": {"dual_interface", "explain_mode", "strict_mode", "multi_version",
                 "portable_export", "budgeted"},
    "migrate": {"incremental", "resumable", "dry_run", "multi_version", "backfill",
                "portable_export", "budgeted"},
    "performance": {"incremental", "batch_stream", "resumable", "explain_mode", "budgeted"},
    "secure": {"strict_mode", "explain_mode", "multi_version", "budgeted", "resumable"},
    "test": {"dual_interface", "batch_stream", "explain_mode", "strict_mode", "multi_version",
             "budgeted"},
    "simulate": {"batch_stream", "explain_mode", "resumable", "budgeted", "multi_version"},
    "operate": {"incremental", "resumable", "dry_run", "backfill", "portable_export",
                "externalized_rules", "multi_version", "explain_mode", "budgeted"},
}
from archetypes_01 import ARCHETYPES_01
from archetypes_02 import ARCHETYPES_02
from archetypes_03 import ARCHETYPES_03
from archetypes_04 import ARCHETYPES_04
from archetypes_05 import ARCHETYPES_05
from archetypes_06 import ARCHETYPES_06

ARCHETYPES = (ARCHETYPES_01 + ARCHETYPES_02 + ARCHETYPES_03 +
              ARCHETYPES_04 + ARCHETYPES_05 + ARCHETYPES_06)
AREAS = {a["key"]: a for a in (AREAS_A + AREAS_B)}

OUT = Path(__file__).resolve().parents[2]
PROBLEMS_DIR = OUT / "problems"
CATALOG_DIR = OUT / "catalog"

TARGET_PHRASES = {
    1: "within a few seconds on a single machine",
    2: "within one second for a typical input",
    3: "under 300 ms at the 95th percentile under the stated load",
    4: "under 150 ms at the 99th percentile at the stated peak",
    5: "under 80 ms at the 99th percentile with the error budget intact",
}

OBLIGATIONS = [
    "The result must be identical when the same input is processed twice with the same configuration.",
    "Memory use must stay bounded as the number of records grows, independently of the total input size.",
    "Every rejected input must carry a reason naming the rule that was violated.",
    "Any state that affects results must be reconstructible from the recorded inputs and configuration.",
    "The implementation must not depend on the host locale, timezone or filesystem ordering.",
    "The deliverable must expose enough intermediate state to explain any result it produces.",
    "Processing must remain correct when the input order changes, unless the contract explicitly defines order.",
    "A failure in one part of the work must not corrupt or block unrelated results.",
    "The tool must be safe to run alongside a second instance operating on the same data.",
    "All resource limits in the problem must be enforced before expensive work begins.",
    "The output must be usable by a caller who has not read the implementation.",
    "The implementation must detect internal inconsistency and report it rather than continuing.",
    "A reviewer must be able to reproduce every reported figure from the artifacts the program writes.",
    "The deliverable must remain responsive while long-running work proceeds.",
    "Every documented behavior must have at least one executable check.",
    "The work must degrade in a documented way when a declared dependency is unavailable.",
    "Long-running operations must respond to cancellation within the documented bound.",
    "The implementation must not silently repair data that the contract requires it to reject.",
]

TITLES = {
    "implement": [
        "Build {artifact} for the {short} with {variant}",
        "Implement {artifact} for the {short}: {variant}",
        "{Artifact} for the {short} that handles {variant}",
    ],
    "design": [
        "Design {artifact} for the {short} under {variant}",
        "Design and prototype {artifact} for the {short}: {variant}",
        "Architect {artifact} for the {short} with {variant}",
    ],
    "diagnose": [
        "Diagnose a failure in {artifact} at the {short}",
        "Find and fix the {metric} defect in {artifact} for the {short}",
        "Explain why {artifact} fails for the {short}: {variant}",
    ],
    "refactor": [
        "Refactor {artifact} for the {short}: {variant}",
        "Restructure {artifact} at the {short} without changing behavior",
        "Untangle {artifact} for the {short} under {variant}",
    ],
    "migrate": [
        "Migrate {artifact} for the {short} with {variant}",
        "Move {artifact} at the {short} to its next representation",
        "Plan and execute a migration of {artifact} at the {short}",
    ],
    "performance": [
        "Make {artifact} fast enough for the {short} under {variant}",
        "Optimize {artifact} at the {short}: {variant}",
        "Meet the {metric} target for {artifact} at the {short}",
    ],
    "secure": [
        "Harden {artifact} for the {short} against {variant}",
        "Close a security gap in {artifact} at the {short}",
        "Threat-model and secure {artifact} for the {short} under {variant}",
    ],
    "test": [
        "Build a test system for {artifact} at the {short}",
        "Test {artifact} for the {short} under {variant}",
        "Expose hidden defects in {artifact} at the {short} with {variant}",
    ],
    "simulate": [
        "Simulate {artifact} for the {short} with {variant}",
        "Model {artifact} for the {short} under {variant}",
        "Build a scenario simulator for {artifact} at the {short}",
    ],
    "operate": [
        "Operate {artifact} for the {short} under {variant}",
        "Automate the lifecycle of {artifact} at the {short}",
        "Make {artifact} production-operable for the {short} with {variant}",
    ],
}


def cap(s):
    return s[:1].upper() + s[1:]


def bare(artifact):
    return re.sub(r"^(a|an) ", "", artifact)


def sentence(s):
    s = cap(s.strip())
    return s if s.endswith((".", "?", "!")) else s + "."


def norm(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def sha(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()



STOPWORDS = {"the", "and", "that", "with", "must", "from", "into", "each", "every",
             "this", "than", "then", "when", "have", "been", "does", "only", "also",
             "their", "there", "which", "while", "must", "should", "over", "under"}


def similarity(a, b):
    wa = {w for w in norm(a).split() if len(w) > 3 and w not in STOPWORDS}
    wb = {w for w in norm(b).split() if len(w) > 3 and w not in STOPWORDS}
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)



def is_near_duplicate(a, b):
    wa = {w for w in norm(a).split() if len(w) > 3 and w not in STOPWORDS}
    wb = {w for w in norm(b).split() if len(w) > 3 and w not in STOPWORDS}
    if not wa or not wb:
        return norm(a) == norm(b)
    overlap = len(wa & wb) / min(len(wa), len(wb))
    return overlap > 0.6 and len(wa & wb) >= 3


def fmt_number(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f} million"
    return f"{n:,}"




DEVICE_DOMAINS = {
    "satellite ground station", "municipal water utility", "rail freight operator",
    "mountain rescue service", "marine salvage contractor", "city traffic control centre",
    "electric scooter fleet", "regional ambulance dispatch", "municipal waste collection",
    "heritage railway", "regional airline", "glacier research station",
    "bike-sharing network", "solar microgrid operator", "commercial fishing fleet",
    "data centre operator", "rural broadband cooperative", "regional bus operator",
    "mountain weather service", "electric vehicle charging network", "public observatory",
    "coastal aquaculture farm", "wildfire response agency", "commercial greenhouse",
    "regional air ambulance", "municipal building inspections", "regional flood warning service",
    "seed bank", "botanical garden", "nature reserve", "independent game studio",
    "independent film distributor", "regional film archive", "regional science centre",
    "public aquarium", "municipal recycling programme", "municipal tree survey team",
    "regional ski patrol", "commercial laundry", "cold-storage logistics company",
}

LARGE_DOMAINS = {
    "satellite ground station", "regional blood bank", "municipal water utility",
    "rail freight operator", "public library network", "university registrar",
    "food bank network", "city traffic control centre", "remote island ferry service",
    "electric scooter fleet", "regional ambulance dispatch", "municipal waste collection",
    "credit union", "regional airline", "school district", "municipal election office",
    "freight forwarder", "solar microgrid operator", "municipal housing authority",
    "commercial fishing fleet", "data centre operator", "school meals provider",
    "cold-storage logistics company", "rural broadband cooperative", "regional bus operator",
    "mountain weather service", "electric vehicle charging network", "publisher's subscription service",
    "regional courier network", "municipal archives", "wildfire response agency",
    "regional telecare service", "regional pharmacy wholesaler", "regional air ambulance",
    "municipal building inspections", "regional flood warning service",
    "municipal recycling programme", "public defender's office", "municipal court",
    "regional newspaper", "regional hospice service", "municipal parking authority",
}

HIGH_VOLUME_AREAS = {
    "backend_apis", "cloud", "databases", "devops", "distributed", "messaging",
    "networking", "performance", "reliability", "search", "storage", "system_design",
    "data_science", "machine_learning", "concurrency", "operating_systems",
}
DEVICE_AREAS = {"embedded", "graphics"}


def scale_phrase(level, rng, area_key):
    if area_key in DEVICE_AREAS:
        return {
            1: "a few hundred events per second in one process",
            2: "thousands of events per second with timing constraints",
            3: "tens of thousands of events per second across components",
            4: "hundreds of thousands of events per second at peak",
            5: "sustained peak load with hard deadlines and injected failures",
        }[level]
    if area_key not in HIGH_VOLUME_AREAS:
        return {
            1: "a few dozen records in a single run",
            2: "a few thousand records updated periodically",
            3: "tens of thousands of records over the working period",
            4: "hundreds of thousands of records across several runs",
            5: "a few million records accumulated over the system's lifetime",
        }[level]
    n = rng.randint(*SCALES[level]["records"])
    formatted = fmt_number(n)
    options = {
        1: [f"{formatted} records in a single export",
            f"{formatted} entries maintained by hand",
            "a few dozen records across two local files"],
        2: [f"about {formatted} records updated daily",
            f"{formatted} rows arriving in a nightly batch",
            f"{formatted} records with corrections applied weekly"],
        3: [f"about {formatted} records per day arriving continuously",
            f"{formatted} records across two interacting systems",
            "tens of thousands of records updated each day"],
        4: [f"{formatted} records per month with bursty traffic",
            "millions of records spread across several services",
            f"about {formatted} records with peaks far above the average"],
        5: ["hundreds of millions of records under continuous load",
            "production volume with multi-node traffic and injected failures",
            "tens of millions of updates per day across regions"],
    }[level]
    return rng.choice(options)


def validate_banks():
    assert set(AREAS) == {a["key"] for a in AREAS_A + AREAS_B}, "duplicate area key"
    assert len(AREAS) == 40, f"expected 40 areas, got {len(AREAS)}"
    keys = [a["key"] for a in ARCHETYPES]
    assert len(keys) == len(set(keys)), "duplicate archetype key"
    levels = Counter(a["level"] for a in ARCHETYPES)
    assert levels == Counter({1: 40, 2: 40, 3: 40, 4: 40, 5: 40}), levels
    for a in ARCHETYPES:
        assert a["area"] in AREAS, a["key"]
        assert a["kind"] in KINDS, a["key"]
        assert len(a["variants"]) == 5, a["key"]
        assert len(a["reqs"]) >= 4, a["key"]
        assert len(a["edges"]) >= 3, a["key"]
        assert len(a["concepts"]) >= 4, a["key"]
        assert a["weight"] in range(1, 11), a["key"]
    for d in DOMAINS:
        assert len(d["entities"]) == 4, d["short"]
    for m in MODIFIERS:
        assert m["min_level"] in range(1, 6), m["key"]
    print(f"Banks valid: {len(ARCHETYPES)} archetypes, {len(AREAS)} areas, "
          f"{len(DOMAINS)} domains, {len(MODIFIERS)} pressures, "
          f"{len(SCOPE_PACKS)} scope packs")


def spec_key(a, vi):
    return f"{a['key']}#v{vi}"


def compose_problem(a, v, d, mod, scope, level, rng):
    kind = a["kind"]
    scale = scale_phrase(level, rng, a["area"])
    lead = rng.choice(KINDS[kind]["leads"]).format(
        Setting=cap(d["setting"]), setting=d["setting"],
        entities=", ".join(d["entities"]), artifact=a["artifact"],
        focus=a["focus"], scale=scale, pressure=d["pressure"],
        failure=d["failure"], metric=a["metric"], domain_short=d["short"],
        cadence=d["cadence"], variant_label=v[0], variant_tail=v[1])
    analysis_kinds = {"design", "diagnose", "refactor", "test", "simulate"}
    pool = ANALYSIS_COMPLICATIONS[level] if kind in analysis_kinds else LEADS_BY_LEVEL[level]
    complication = rng.choice(pool)
    parts = [lead, complication]
    if mod:
        parts.append(mod["clause"])
    parts.append(f"The specific focus is {v[0]}: {v[1]}.")
    parts.append(rng.choice(STAKES_BY_LEVEL[level]))
    text = " ".join(parts)
    text = re.sub(r"\s+", " ", text).strip()
    return text, scale


def compose_objective(a, v, d, kind, rng, scale):
    return rng.choice(KINDS[kind]["objectives"]).format(
        artifact=a["artifact"], artifact_bare=bare(a["artifact"]), focus=a["focus"],
        variant_label=v[0], domain_short=f"the {d['short']}", failure=d["failure"],
        metric=a["metric"], entities=", ".join(d["entities"]), scale=scale)


KIND_DELIVERABLES = {
    "implement": [
        "Deliver {artifact} as a Python package with one documented entry point, a short usage example and no required edits before running.",
        "Package {artifact} so a reviewer can run the documented example without installing anything or editing the source.",
        "Provide a documented entry point for {artifact}, a minimal example, and a README that states what it does and does not do.",
    ],
    "design": [
        "Write a compact design document for {artifact} covering components, interfaces, data flow and failure handling, with a text diagram.",
        "Produce a short architecture note for {artifact} that lets a reviewer predict where it breaks first.",
        "Specify {artifact} in one document: responsibilities, interfaces, budgets and the failure behavior of each boundary.",
    ],
    "diagnose": [
        "Produce a minimal, deterministic reproduction of the failure in {artifact}, with the exact commands to run it.",
        "Deliver a reproduction script for {artifact} that fails before the fix and passes after it.",
        "Isolate the defect in {artifact} in a reproduction that a reviewer can run with one command.",
    ],
    "refactor": [
        "Write characterization tests for {artifact} that pin current behavior, including errors, before restructuring.",
        "Capture the behavior of {artifact} in executable tests before changing any structure.",
        "Build a behavior baseline for {artifact} that survives every refactoring step unchanged.",
    ],
    "migrate": [
        "Map every source field and value of {artifact} to its destination, including losses and transformations.",
        "Produce a field-by-field mapping for {artifact} with an explicit rule for every transformation and omission.",
        "Document the migration plan for {artifact} so each source value has one defined destination.",
    ],
    "performance": [
        "Provide a benchmark harness for {artifact} with a documented workload, warm-up and measurement method.",
        "Build a reproducible benchmark for {artifact} and record the baseline before changing anything.",
        "Create a measurement harness for {artifact} that separates warm-up, steady state and tail behavior.",
    ],
    "secure": [
        "Write a threat model for {artifact} with assets, actors, trust boundaries and ranked abuse cases.",
        "Produce a short threat model for {artifact} that names each trust boundary and the abuse case it must resist.",
        "Enumerate the assets, actors and entry points of {artifact} before implementing any mitigation.",
    ],
    "test": [
        "Derive an explicit coverage matrix for {artifact} mapping each specification clause to at least one test.",
        "Produce a test plan for {artifact} that names the risk each test addresses and the clause it covers.",
        "Build an executable specification for {artifact} with a traceable mapping from requirements to tests.",
    ],
    "simulate": [
        "Define the entities, parameters, state variables and update rules of {artifact} unambiguously.",
        "Specify the model behind {artifact} so another engineer could implement the same simulation from the description.",
        "State the state variables and transition rules of {artifact} before writing any simulation code.",
    ],
    "operate": [
        "Provide start, stop, health-check and status commands for {artifact} that work unattended.",
        "Deliver a documented lifecycle for {artifact}: start, stop, health, rotation and recovery.",
        "Make every operational action on {artifact} available as a non-interactive command with a documented effect.",
    ],
}

def choose_requirements(a, v, d, kind, area, mod, scope, level, rng, salt):
    r = random.Random(sha(f"{a['key']}|{v[0]}|{d['short']}|{level}|{salt}|req"))
    kreqs = list(KINDS[kind]["reqs"])
    kreqs[0] = r.choice(KIND_DELIVERABLES[kind]).format(artifact=a["artifact"])
    arch = r.sample(a["reqs"], 2)
    obligation = r.choice(OBLIGATIONS).format(artifact=a["artifact"])
    scope_req = scope["req"]
    area_req = r.choice(area["reqs"])
    items = {
        1: [kreqs[0], arch[0], obligation, scope_req],
        2: [kreqs[0], arch[0], arch[1], scope_req, obligation],
        3: [kreqs[0], arch[0], arch[1], scope_req, area_req],
        4: [kreqs[0], arch[0], arch[1], scope_req, area_req, mod["req"] if mod else obligation],
        5: [kreqs[0], arch[0], arch[1], scope_req, area_req, mod["req"] if mod else obligation],
    }[level]
    seen, out = set(), []
    for item in items:
        if any(is_near_duplicate(item, prev) for prev in out):
            continue
        key = norm(item)
        if key not in seen:
            seen.add(key)
            out.append(item)
    if len(out) < 4:
        for item in kreqs[1:] + a["reqs"] + area["reqs"]:
            if norm(item) not in seen and not any(is_near_duplicate(item, prev) for prev in out):
                seen.add(norm(item))
                out.append(item)
            if len(out) >= 4:
                break
    return out


def choose_acceptance(a, v, d, kind, area, mod, scope, level, rng, salt):
    r = random.Random(sha(f"{a['key']}|{v[0]}|{d['short']}|{level}|{salt}|acc"))
    target = TARGET_PHRASES[level]
    items = [
        r.choice(KINDS[kind]["accepts"]),
        r.choice(area["accepts"]),
        scope["accept"],
        (f"The {a['metric']} figure is reported with its measurement method and meets the target "
         f"({target}) at the documented scale." if kind == "performance" else
         f"The {a['metric']} figure is reported with its measurement method and is consistent with "
         f"the stated scale and objectives."),
        f"The behavior named under {v[0]} is observable in the produced output, not only in internal state.",
        f"A reviewer can run the documented scenario for the {d['short']} end to end from a clean checkout without installing anything.",
    ]
    if mod:
        items.append(mod["accept"])
    keep = 4 if level <= 2 else 5
    r.shuffle(items)
    out, seen = [], set()
    for item in items:
        key = norm(item)
        if key not in seen:
            seen.add(key)
            out.append(item)
        if len(out) == keep:
            break
    return out


def choose_edges(a, v, d, area, mod, scope, level, rng, salt):
    r = random.Random(sha(f"{a['key']}|{v[0]}|{d['short']}|{level}|{salt}|edge"))
    items = list(r.sample(a["edges"], 2))
    items.append(v[2])
    items.append(r.choice(area["edges"]))
    if mod:
        items.append(mod["edge"])
    items.append(scope["edge"])
    keep = 4 if level <= 2 else 5
    out, seen = [], set()
    for item in items:
        key = norm(item)
        if key not in seen:
            seen.add(key)
            out.append(item)
        if len(out) == keep:
            break
    return out


def choose_constraints(a, d, kind, area, mod, level, scale, rng, salt):
    r = random.Random(sha(f"{a['key']}|{d['short']}|{level}|{salt}|con"))
    items = [
        area["env"],
        f"Target scale: {scale}.",
        a["constraint"],
        "All work must run and be verified locally; no internet access is available.",
        r.choice(KINDS[kind]["constraints"]),
    ]
    if mod:
        items.insert(3, mod["constraint"])
    keep = 4 if level == 1 else 5
    out, seen = [], set()
    for item in items:
        key = norm(item)
        if key not in seen:
            seen.add(key)
            out.append(item)
        if len(out) == keep:
            break
    return out


def make_title(a, v, d, kind, rng):
    pattern = rng.choice(TITLES[kind])
    return pattern.format(
        artifact=a["artifact"], Artifact=cap(a["artifact"]),
        short=d["short"], variant=v[0], metric=a["metric"])


def build():
    validate_banks()
    PROBLEMS_DIR.mkdir(parents=True, exist_ok=True)
    CATALOG_DIR.mkdir(parents=True, exist_ok=True)

    by_level = defaultdict(list)
    for a in ARCHETYPES:
        for vi, v in enumerate(a["variants"]):
            by_level[a["level"]].append((a, v, vi))

    used_titles = set()
    used_specs = set()
    used_texts = set()
    used_pairs = set()
    used_triples = set()
    scope_counts = Counter()
    problems = []
    title_collisions = 0
    spec_collisions = 0

    for level, meta in LEVELS.items():
        lo, hi = meta["band"]
        n_problems = hi - lo + 1
        specs = list(by_level[level])
        random.Random(1000 + level).shuffle(specs)
        decks = {i: [] for i in range(len(specs))}
        usage = Counter()
        assignments = []

        allowed_mods = [m for m in MODIFIERS if m["min_level"] <= level]
        allowed_scopes = [s for s in SCOPE_PACKS if s["min_level"] <= level]
        recent_domains = []
        recent_mods = []

        def next_domain(si, spec):
            deck = decks[si]
            while True:
                if not deck:
                    archetype = specs[si][0]
                    pool = [x for x in DOMAINS
                            if (archetype["area"] not in HIGH_VOLUME_AREAS or x["short"] in LARGE_DOMAINS)
                            and (archetype["area"] not in DEVICE_AREAS or x["short"] in DEVICE_DOMAINS)]
                    fresh = list(pool)
                    random.Random(sha(f"deck|{level}|{si}|{len(assignments)}")).shuffle(fresh)
                    if recent_domains and fresh[0]["short"] == recent_domains[-1]:
                        fresh.append(fresh.pop(0))
                    deck.extend(fresh)
                d = deck.pop(0)
                if (spec_key(specs[si][0], specs[si][2]), d["short"]) not in used_pairs:
                    return d

        attempts_budget = 400_000
        attempts = 0
        while len(assignments) < n_problems:
            attempts += 1
            if attempts > attempts_budget:
                raise RuntimeError(f"gave up generating level {level} at {len(assignments)}")
            order = list(range(len(specs)))
            random.Random(7000 + level * 97 + len(assignments)).shuffle(order)
            for si in order:
                if len(assignments) >= n_problems:
                    break
                a, v, vi = specs[si]
                skey = spec_key(a, vi)
                if (skey, level) in usage and usage[(skey, level)] > math.ceil(n_problems / len(specs)) + 1:
                    continue
                d = next_domain(si, specs[si])
                if level == 1:
                    mod = None
                else:
                    allowed = [m for m in allowed_mods
                               if (skey, d["short"], m["key"]) not in used_triples]
                    if not allowed:
                        continue
                    mod = random.Random(sha(f"mod|{skey}|{d['short']}|{level}|{usage[(skey, level)]}")).choice(allowed)
                kind_scopes = [x for x in allowed_scopes if x["key"] in KIND_SCOPES[a["kind"]]]
                scope_rng = random.Random(sha(f"scope|{skey}|{d['short']}|{level}|{usage[(skey, level)]}"))
                tiebreak = {x["key"]: scope_rng.random() for x in kind_scopes}
                scope = min(kind_scopes,
                            key=lambda x: (scope_counts[(skey, x["key"])], tiebreak[x["key"]]))
                scope_counts[(skey, scope["key"])] += 1
                salt = 0
                for salt in range(60):
                    rng = random.Random(sha(f"p|{skey}|{d['short']}|{mod['key'] if mod else 'none'}|{level}|{salt}"))
                    text, scale = compose_problem(a, v, d, mod, scope, level, rng)
                    reqs = choose_requirements(a, v, d, a["kind"], AREAS[a["area"]], mod, scope, level, rng, salt)
                    acc = choose_acceptance(a, v, d, a["kind"], AREAS[a["area"]], mod, scope, level, rng, salt)
                    edges = choose_edges(a, v, d, AREAS[a["area"]], mod, scope, level, rng, salt)
                    cons = choose_constraints(a, d, a["kind"], AREAS[a["area"]], mod, level, scale, rng, salt)
                    objective = compose_objective(a, v, d, a["kind"], rng, scale)
                    spec_fp = sha("|".join(norm(x) for x in reqs + acc + edges))
                    text_fp = sha(norm(text))
                    if spec_fp in used_specs:
                        spec_collisions += 1
                        continue
                    if text_fp in used_texts:
                        continue
                    title = make_title(a, v, d, a["kind"], rng)
                    if norm(title) in used_titles:
                        alt = [rng.choice(TITLES[a["kind"]]) for _ in range(4)]
                        for pattern in alt:
                            candidate = pattern.format(artifact=a["artifact"], Artifact=cap(a["artifact"]),
                                                       short=d["short"], variant=v[0], metric=a["metric"])
                            if norm(candidate) not in used_titles:
                                title = candidate
                                break
                        else:
                            title = f"{title} ({d['short']})"
                            if norm(title) in used_titles:
                                title_collisions += 1
                                continue
                    break
                else:
                    continue

                used_specs.add(spec_fp)
                used_texts.add(text_fp)
                used_titles.add(norm(title))
                used_pairs.add((skey, d["short"]))
                used_triples.add((skey, d["short"], mod["key"] if mod else "none"))
                usage[(skey, level)] += 1
                recent_domains.append(d["short"])
                recent_mods.append(mod["key"] if mod else "none")
                score = (a["weight"] * 3 + (mod["weight"] if mod else 0) * 2 + vi +
                         len(reqs) + len(acc))
                assignments.append(dict(
                    level=level, score=score, a=a, v=v, vi=vi, d=d, mod=mod,
                    scope=scope, problem=text, objective=objective,
                    requirements=reqs, acceptance=acc, edges=edges,
                    constraints=cons, title=title, scale=scale,
                ))

        # Order by complexity, then spread areas so the same subject does not
        # run for long stretches.
        assignments.sort(key=lambda x: (x["score"], x["a"]["key"]))
        ordered = []
        pending = assignments[:]
        last_area = None
        while pending:
            pick = 0
            for i, cand in enumerate(pending[:60]):
                if cand["a"]["area"] != last_area:
                    pick = i
                    break
            item = pending.pop(pick)
            ordered.append(item)
            last_area = item["a"]["area"]

        for offset, item in enumerate(ordered):
            item["id"] = lo + offset
            problems.append(item)

        print(f"Level {level} ({meta['label']}): {len(ordered)} problems, "
              f"{len(set(x['a']['key'] for x in ordered))} archetypes")

    assert len(problems) == 20000, len(problems)
    assert [p["id"] for p in problems] == list(range(1, 20001))

    # write problems
    for p in problems:
        p["file"] = f"{((p['id']-1)//500)*500+1:05d}-{((p['id']-1)//500+1)*500:05d}.md"

    files = defaultdict(list)
    for p in problems:
        files[p["file"]].append(p)

    for fname, items in sorted(files.items()):
        assert len(items) == 500, (fname, len(items))
        first, last = items[0]["id"], items[-1]["id"]
        assert first == int(fname[:5]) and last == int(fname[6:11]), fname
        lines = [f"# Software Engineering Gym - Problems {first:05d} to {last:05d}", "",
                 "Solve each problem independently in Python. No solutions are provided.", ""]
        for p in items:
            lines += render_problem_md(p)
        (PROBLEMS_DIR / fname).write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

    # catalog
    with (CATALOG_DIR / "problems.jsonl").open("w", encoding="utf-8") as fh:
        for p in problems:
            fh.write(json.dumps(catalog_record(p), ensure_ascii=True) + "\n")

    with (CATALOG_DIR / "problems.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "title", "difficulty", "area", "area_label", "archetype",
                    "variant", "domain", "pressure", "scope", "concepts", "file"])
        for p in problems:
            rec = catalog_record(p)
            w.writerow([rec["id"], rec["title"], rec["difficulty"], rec["area"],
                        rec["area_label"], rec["archetype"], rec["variant"],
                        rec["domain"], rec["pressure"], rec["scope"],
                        "; ".join(rec["concepts"]), rec["file"]])

    stats = build_stats(problems)
    (OUT / "catalog" / "generation_stats.json").write_text(
        json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(stats["summary"], indent=2))
    print(f"Title collisions avoided: {title_collisions}; spec collisions retried: {spec_collisions}")


def catalog_record(p):
    return {
        "id": f"{p['id']:05d}",
        "title": p["title"],
        "difficulty": LEVELS[p["level"]]["label"],
        "level": p["level"],
        "area": p["a"]["area"],
        "area_label": AREAS[p["a"]["area"]]["label"],
        "archetype": p["a"]["key"],
        "variant": p["v"][0],
        "domain": p["d"]["short"],
        "pressure": p["mod"]["key"] if p["mod"] else "none",
        "scope": p["scope"]["key"],
        "concepts": p["a"]["concepts"],
        "file": p["file"],
    }


def render_problem_md(p):
    out = [f"## Problem {p['id']:05d}: {p['title']}", "",
           f"**ID:** {p['id']:05d}", "",
           f"**Difficulty:** {LEVELS[p['level']]['label']}", "",
           f"**Problem:** {p['problem']}", "",
           f"**Objective:** {p['objective']}", "",
           "**Requirements:**"]
    for i, r in enumerate(p["requirements"], 1):
        out.append(f"{i}. {r}")
    out += ["", "**Constraints and assumptions:**"]
    for c in p["constraints"]:
        out.append(f"- {sentence(c)}")
    out += ["", "**Acceptance criteria:**"]
    for a in p["acceptance"]:
        out.append(f"- {sentence(a)}")
    out += ["", "**Important cases:**"]
    for e in p["edges"]:
        out.append(f"- {sentence(e)}")
    out.append(f"**Concepts involved:** {', '.join(p['a']['concepts'])}.")
    out += ["", "---", ""]
    return out


def build_stats(problems):
    area_counts = Counter(p["a"]["area"] for p in problems)
    level_area = defaultdict(Counter)
    for p in problems:
        level_area[p["level"]][p["a"]["area"]] += 1
    archetype_counts = Counter(p["a"]["key"] for p in problems)
    domain_counts = Counter(p["d"]["short"] for p in problems)
    mod_counts = Counter(p["mod"]["key"] if p["mod"] else "none" for p in problems)
    scope_counts = Counter(p["scope"]["key"] for p in problems)
    diff_counts = Counter(LEVELS[p["level"]]["label"] for p in problems)
    lengths = [len(p["problem"]) for p in problems]
    return {
        "summary": {
            "problems": len(problems),
            "difficulties": dict(diff_counts),
            "areas": len(area_counts),
            "archetypes": len(archetype_counts),
            "domains": len(domain_counts),
            "archetype_usage_min": min(archetype_counts.values()),
            "archetype_usage_max": max(archetype_counts.values()),
            "domain_usage_min": min(domain_counts.values()),
            "domain_usage_max": max(domain_counts.values()),
            "problem_length_avg": round(sum(lengths) / len(lengths)),
            "problem_length_max": max(lengths),
        },
        "area_counts": dict(sorted(area_counts.items())),
        "level_area_counts": {str(k): dict(v) for k, v in sorted(level_area.items())},
        "pressure_counts": dict(mod_counts),
        "scope_counts": dict(scope_counts),
        "archetype_counts": dict(sorted(archetype_counts.items())),
        "domain_counts": dict(sorted(domain_counts.items())),
    }


if __name__ == "__main__":
    build()
