"""Domain-typed behavioral problem synthesizer for the 20,000-problem Software Engineering Gym.

Each handcrafted mechanism specification represents a real CS or software engineering
artifact with concrete inputs/outputs, deterministic behavioral rules, verifiable
acceptance checks, specific edge cases, a concrete real-world defect, and a concrete
interacting extension.

Each mechanism is synthesized into 8 structurally distinct engineering challenges tailored
to its typed family (never random domain mashups, never boilerplate filler, never spoilers).
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from typing import Iterable

DIFFICULTIES = ("Beginner", "Easy", "Intermediate", "Advanced", "Expert")

# Exact tier mapping per base_tier for the 8 lenses (indices 0..7):
# Tier 0 (750 specs): 4 Beginner (lenses 0,1,2,3) + 4 Easy (lenses 4,5,6,7)
# Tier 1 (500 specs): 3 Easy (lenses 0,1,2) + 5 Intermediate (lenses 3,4,5,6,7)
# Tier 2 (600 specs): 5 Intermediate (lenses 0,1,2,3,4) + 3 Advanced (lenses 5,6,7)
# Tier 3 (450 specs): 6 Advanced (lenses 0,1,2,3,4,5) + 2 Expert (lenses 6,7)
# Tier 4 (200 specs): 8 Expert (lenses 0..7)
TIER_LENS_DIFFICULTY = {
    0: (0, 0, 0, 0, 1, 1, 1, 1),
    1: (1, 1, 1, 2, 2, 2, 2, 2),
    2: (2, 2, 2, 2, 2, 3, 3, 3),
    3: (3, 3, 3, 3, 3, 3, 4, 4),
    4: (4, 4, 4, 4, 4, 4, 4, 4),
}

LENS_COMPLEXITY_OFFSET = (0.00, 0.12, 0.22, 0.34, 0.46, 0.62, 0.74, 0.88)

_AN_ACRONYMS = {
    "a", "e", "f", "h", "i", "l", "m", "n", "o", "r", "s", "x",
    "ac", "acl", "ad", "aes", "ai", "api", "arp", "ast", "avl",
    "ebpf", "edf", "elf", "ema", "etag", "etl",
    "fft", "fpu", "fsm",
    "hdr", "hkdf", "hmac", "hotp", "hnsw", "html", "http", "https",
    "i2c", "i18n", "iac", "iban", "icmp", "icu", "id", "ieee", "ini", "io",
    "ip", "ipc", "ipv4", "ipv6", "ir", "isbn", "iso", "ivf",
    "l1", "l2", "lca", "lcp", "lcs", "leb128", "lfu", "ll", "lru", "lsm", "lsn", "ltl", "lww",
    "mac", "mdp", "mfa", "mime", "ml", "mlfq", "mmap", "mqtt", "mst", "mvcc",
    "nat", "nfa", "nfc", "nmea", "ntp",
    "obb", "occ", "ocr", "oklab", "orm", "os",
    "rb", "rbac", "rc", "rdb", "rdf", "rebac", "resp", "rfc", "rgb", "rle",
    "rm", "rms", "roc", "rpc", "rr", "rsa", "rss", "rt", "rto", "rpo", "rtt",
    "sat", "sbom", "scc", "scd", "sli", "slo", "smtp", "snappy", "spi", "sql",
    "sre", "srgb", "ssa", "ssh", "ssi", "ssrf", "sst", "sstable", "stm", "svg",
    "x509", "xml", "xor", "xss",
}
_A_EXCEPTIONS = {
    "eu", "euro", "european", "one", "once", "u", "uart", "ucb", "udp", "ui", "ulid",
    "unicode", "unified", "uniform", "union", "unique", "unit", "unix", "uri", "url",
    "usage", "user", "utf", "utf-8", "utf-16", "utf8", "utf16", "utility", "uuid", "ux",
}
_AN_WORDS = {"hour", "hourly", "honest", "heir", "herb", "11", "18", "8", "80", "800"}


def article(phrase: str) -> str:
    """Return 'a' or 'an' phonetically matched to the opening token of phrase."""
    m = re.match(r"^\s*([A-Za-z0-9_-]+)", phrase)
    if not m:
        return "a"
    raw = m.group(1)
    low = raw.lower()
    head = low.split("-")[0]
    if low in _A_EXCEPTIONS or head in _A_EXCEPTIONS:
        return "a"
    if low in _AN_WORDS or head in _AN_WORDS:
        return "an"
    if raw.isupper() and len(raw) >= 2:
        if low in _AN_ACRONYMS or head in _AN_ACRONYMS:
            return "an"
        if low.startswith(("u", "y")):
            return "a"
        return "an" if raw[0] in "AEFHILMNORSX" else "a"
    if low in _AN_ACRONYMS or head in _AN_ACRONYMS:
        return "an"
    if low.startswith(("uni", "use", "usu", "uti", "eur", "one-")):
        return "a"
    return "an" if low[0] in "aeiou" else "a"


def a_an(phrase: str) -> str:
    return f"{article(phrase)} {phrase}"


def cap_first(text: str) -> str:
    return text[0].upper() + text[1:] if text else text


def _clean_prose(text: str) -> str:
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", text.strip())
    s = re.sub(r"([A-Za-z0-9`\]\)\}])(!+)(?=\s*(?:[);,]|$))", r"\1", s)
    return s


def strip_dot(text: str) -> str:
    return _clean_prose(text).rstrip(". ")


def clean_sentence(text: str) -> str:
    s = _clean_prose(text)
    if not s:
        return s
    s = s[0].upper() + s[1:]
    if s[-1] not in ".!?":
        s += "."
    return s


def title_case_phrase(phrase: str) -> str:
    """Clean engineering title casing that preserves acronyms, technical casing, and hyphenated words."""
    minor = {
        "a", "an", "and", "as", "at", "by", "for", "from", "in", "into",
        "of", "on", "or", "over", "per", "the", "to", "under", "via", "with", "without",
    }

    def tc_seg(seg: str, force_cap: bool) -> str:
        if not seg:
            return seg
        if any(c.isupper() for c in seg[1:]) or seg.isupper() or re.match(r"^[a-z]\d", seg):
            return seg
        if not force_cap and seg.lower() in minor:
            return seg.lower()
        return seg[0].upper() + seg[1:]

    words = phrase.split()
    out = []
    for idx, w in enumerate(words):
        edge = (idx == 0 or idx == len(words) - 1)
        if "-" in w and not w.startswith("-") and not w.endswith("-"):
            parts = w.split("-")
            out.append("-".join(tc_seg(p, force_cap=(edge or j == 0 or j == len(parts) - 1)) for j, p in enumerate(parts)))
        else:
            out.append(tc_seg(w, force_cap=edge))
    return " ".join(out)


def pick(key: str, options: tuple[str, ...]) -> str:
    h = int(hashlib.blake2b(key.encode("utf-8"), digest_size=4).hexdigest(), 16)
    return options[h % len(options)]


def _is_topic_label(phrase: str) -> bool:
    s = phrase.strip()
    if not s:
        return True
    words = s.split()
    if len(words) > 4:
        return False
    if any(ch in s for ch in ("=", "->", "(", ")", "[", "]", "{", "}", "'", '"', "`", ":", "/", "%", "<", ">")):
        return False
    if any(ch.isdigit() for ch in s):
        return False
    assertion_verbs = {
        "returns", "yields", "emits", "rejects", "flags", "detects", "matches",
        "passes", "fails", "converts", "proves", "solves", "catches", "accepts",
        "blocks", "preserves", "prevents", "recovers", "splits", "merges", "evicts",
        "drops", "keeps", "sorts", "ranks", "computes", "produces", "identifies",
        "reports", "shrinks", "distinguishes", "removes", "accepted", "rejected",
        "detected", "verified", "flagged", "blocked",
    }
    if any(w.lower().strip(".,;") in assertion_verbs for w in words):
        return False
    return True


def split_pair(text: str) -> tuple[str, str]:
    if " | " in text:
        a, b = text.split(" | ", 1)
        b_clean = strip_dot(b)
        return strip_dot(a), ("" if _is_topic_label(b_clean) else b_clean)
    if "; " in text:
        a, b = text.split("; ", 1)
        b_clean = strip_dot(b)
        return strip_dot(a), ("" if _is_topic_label(b_clean) else b_clean)
    return strip_dot(text), ""


@dataclass(frozen=True)
class MechanismSpec:
    slug: str
    name: str
    family: str
    domain: str
    tier: int
    sub: int
    io_model: str
    core_rule: str
    core_check: str
    edge_cases: str
    bug_fact: str
    ext_fact: str
    concepts: str


FAMILY_PROFILES: dict[str, dict[str, str]] = {
    "beginner_logic": {
        "context_lead": "A foundational software utility requires deterministic logic for",
        "env_note": "Single-process in-memory Python using the standard library; no external services or persistence are needed.",
        "stream_noun": "batch record table",
        "stream_cap": "a configurable maximum record count and deterministic output ordering",
        "refactor_smell": "interleaves raw input parsing, rule evaluation, and formatted text output inside a single monolithic function with hidden global settings",
        "refactor_goal": "separate input validation, pure calculation, and report formatting into independently testable functions",
        "compare_a": "baseline rule evaluation",
        "compare_b": "policy-extended rule evaluation",
        "compare_metrics": "case-by-case output parity, disagreement count, and rejected-record totals",
    },
    "formats_codecs": {
        "context_lead": "A data interchange layer must reliably handle external payloads for",
        "env_note": "Pure Python standard library operating on strings or byte sequences in memory; do not delegate the core codec to a third-party parser package.",
        "stream_noun": "chunked incremental byte or text stream",
        "stream_cap": "arbitrary chunk splits (down to 1 byte or character per chunk) and an explicit maximum frame or record buffer size",
        "refactor_smell": "buffers the whole payload in mutable globals while mixing lexical scanning, escape decoding, and structural validation in one nested loop",
        "refactor_goal": "separate framing/tokenization, decoding, and validation into clean, stateless stages with exact offset tracking",
        "compare_a": "whole-payload buffered decoding",
        "compare_b": "bounded-buffer incremental streaming decoding",
        "compare_metrics": "decoded output equivalence, peak buffered bytes, and exact error-offset accuracy",
    },
    "data_structures": {
        "context_lead": "An application subsystem relies on strict structural invariants for",
        "env_note": "Build the structure directly in standard-library Python without delegating its core mechanics to a prebuilt equivalent container.",
        "stream_noun": "bounded-capacity operation sequence",
        "stream_cap": "an explicit capacity ceiling, deterministic eviction or rejection rules, and consistent structural bookkeeping",
        "refactor_smell": "leaks internal node or array references directly to callers and duplicates invariant checks across mutating operations",
        "refactor_goal": "encapsulate internal representation behind a clean abstract interface with defensive boundaries and centralized invariant checks",
        "compare_a": "a straightforward linear-scan baseline container",
        "compare_b": "the specialized indexed or hierarchical data structure",
        "compare_metrics": "operation counts, memory overhead per stored item, and worst-case lookup or update cost across deterministic workloads",
    },
    "algorithms_graphs": {
        "context_lead": "A computational engine must answer deterministic decision or optimization queries for",
        "env_note": "Standard-library Python with deterministic tie-breaking; avoid unguarded recursion depths on larger valid instances.",
        "stream_noun": "incremental or windowed query sequence",
        "stream_cap": "bounded working state per query, explicit step budgets, and canonical tie-breaking",
        "refactor_smell": "combines input normalization, traversal state mutation, and result reconstruction into one opaque routine with magic sentinel values",
        "refactor_goal": "separate input normalization, core solver transitions, and witness/result reconstruction into composable units",
        "compare_a": "an exhaustive or unpruned reference baseline on small fixtures",
        "compare_b": "the structured polynomial or pruned solver",
        "compare_metrics": "exact result parity on small fixtures, state expansions, and scaling behavior on adversarial input shapes",
    },
    "math_numerics": {
        "context_lead": "An analytical computation module requires numerically disciplined results for",
        "env_note": "Standard-library Python using exact integers, Decimal, Fraction, or explicitly bounded floating-point arithmetic; reject NaN and infinity unless stated.",
        "stream_noun": "online single-pass numerical stream",
        "stream_cap": "O(1) or fixed-window auxiliary state without retaining the full historical observation list",
        "refactor_smell": "hardcodes magic tolerances, mixes binary floats with exact decimals silently, and swallows division-by-zero into zero",
        "refactor_goal": "isolate numeric representation policy, core mathematical evaluation, and explicit tolerance/error diagnostics",
        "compare_a": "naive single-pass binary floating-point calculation",
        "compare_b": "numerically stabilized or exact rational/fixed-point calculation",
        "compare_metrics": "absolute and relative residual error, cancellation cases, and convergence or iteration counts",
    },
    "storage_databases": {
        "context_lead": "A local persistence or query component enforces strict durability and consistency rules for",
        "env_note": "Standard-library Python using byte buffers, local files, or local SQLite where appropriate; simulate crashes via explicit truncation or fault hooks.",
        "stream_noun": "bounded-memory log or page stream",
        "stream_cap": "an explicit page or frame budget, deterministic flush checkpoints, and safe recovery from truncated trailing writes",
        "refactor_smell": "tangles byte-level framing, transaction state, and query evaluation inside one stateful class with implicit filesystem side effects",
        "refactor_goal": "separate framing/serialization, storage state management, and recovery/query orchestration behind injectable I/O boundaries",
        "compare_a": "an unindexed full-scan or uncompacted baseline",
        "compare_b": "the indexed, compacted, or buffered storage strategy",
        "compare_metrics": "pages or records scanned, write amplification, recovery offset accuracy, and exact query result equivalence",
    },
    "os_memory": {
        "context_lead": "A systems-level simulator models low-level resource management for",
        "env_note": "Simulate memory regions, ticks, processes, or disk blocks deterministically in standard-library Python; no kernel privileges or OS-specific syscalls are required.",
        "stream_noun": "tick-driven discrete-event trace",
        "stream_cap": "fixed memory or slot capacity, deterministic tie-breaking on equal timestamps, and zero leaked allocations",
        "refactor_smell": "mutates shared global process or block tables inline during event dispatch and interleaves policy decisions with trace formatting",
        "refactor_goal": "decouple resource table invariants, scheduling or allocation policy, and deterministic trace recording",
        "compare_a": "a simple FIFO or first-fit baseline policy",
        "compare_b": "the specialized scheduling, replacement, or coalescing policy",
        "compare_metrics": "fragmentation ratio, miss or fault rate, turnaround and wait latency, and starvation bounds",
    },
    "concurrency_async": {
        "context_lead": "A concurrent coordination subsystem must preserve safety and progress guarantees for",
        "env_note": "Implement in standard-library Python using threads, asyncio, or an explicit deterministic interleaving harness so races are reproducibly testable.",
        "stream_noun": "interleaved concurrent operation trace",
        "stream_cap": "bounded queue or waiter capacities, explicit timeout or cancellation hooks, and deterministic deadlock or starvation checks",
        "refactor_smell": "acquires locks in inconsistent ad-hoc orders, exposes shared mutable state across tasks, and relies on wall-clock sleeps for synchronization",
        "refactor_goal": "encapsulate synchronization behind explicit state transitions, injectable clock/scheduler hooks, and strict ownership boundaries",
        "compare_a": "coarse-grained serialized execution",
        "compare_b": "fine-grained or optimistic concurrent execution",
        "compare_metrics": "safety-invariant preservation, throughput under contention, tail wait latency, and abort or retry counts",
    },
    "networking_protocols": {
        "context_lead": "A network protocol handler must process untrusted wire frames and connection state for",
        "env_note": "Model wire packets, timers, and link impairments deterministically in standard-library Python; live internet access is not required.",
        "stream_noun": "fragmented packet and timer event stream",
        "stream_cap": "an explicit maximum segment or frame size, bounded reassembly buffers, and deterministic retransmission timers",
        "refactor_smell": "mixes raw byte parsing, protocol state transitions, and blocking socket calls inside one loop that cannot be tested deterministically offline",
        "refactor_goal": "adopt a sans-I/O state-machine architecture separating wire codecs, state transitions, and emitted timer/output actions",
        "compare_a": "a conservative stop-and-wait or fixed-interval baseline",
        "compare_b": "the windowed, adaptive, or cached protocol strategy",
        "compare_metrics": "goodput, retransmission count, buffer occupancy, and state-machine compliance under packet loss and reordering",
    },
    "web_backend_apis": {
        "context_lead": "A backend service endpoint or integration gateway must uphold strict request-response guarantees for",
        "env_note": "Standard-library Python modeling API requests, responses, clocks, and local state deterministically; no external server framework or network broker is required.",
        "stream_noun": "multi-client request and retry stream",
        "stream_cap": "per-client payload limits, bounded deduplication or rate-limit windows, and explicit deterministic clock progression",
        "refactor_smell": "parses headers, enforces policy and idempotency rules, mutates storage, and serializes status payloads inside one handler function",
        "refactor_goal": "split request decoding, domain policy enforcement, storage commit, and response encoding into composable service layers",
        "compare_a": "stateless direct request handling without coordination guards",
        "compare_b": "guarded handling with explicit idempotency, batching, or rate-control policies",
        "compare_metrics": "duplicate-effect count, rejection breakdown by error reason, and quota fairness across clients",
    },
    "security_auth": {
        "context_lead": "A security-sensitive trust boundary must fail closed and resist untrusted input for",
        "env_note": "Standard-library Python (`hashlib`, `hmac`, `secrets`, `urllib.parse`, etc.); use standard cryptographic primitives rather than custom ciphers.",
        "stream_noun": "time-windowed credential or policy evaluation stream",
        "stream_cap": "explicit key or token lifetime bounds, strict deny-by-default fallbacks, and constant-time digest checks where applicable",
        "refactor_smell": "scatters ad-hoc allow checks across callers, logs raw secrets on failure paths, and defaults to permissive access when parsing fails",
        "refactor_goal": "centralize policy evaluation behind a single fail-closed decision engine with redaction-safe structured audit events",
        "compare_a": "a permissive blocklist or naive string-matching check",
        "compare_b": "a canonicalized, fail-closed allowlist or cryptographic verification boundary",
        "compare_metrics": "bypass counterexamples rejected, false-positive rate on legitimate inputs, and audit-log completeness without secret leakage",
    },
    "frontend_a11y_i18n": {
        "context_lead": "A browserless UI logic, accessibility, or localization engine must guarantee consistent interaction semantics for",
        "env_note": "Represent element trees, style rules, locales, or interaction events as plain Python structures using the standard library; no browser or GUI runtime is required.",
        "stream_noun": "incremental UI event and tree-update sequence",
        "stream_cap": "deterministic tree traversal order, bounded history or focus stacks, and explicit locale or viewport settings",
        "refactor_smell": "mutates element trees in place during event dispatch while coupling accessibility or layout checks directly to display string generation",
        "refactor_goal": "separate immutable UI tree state, pure interaction/accessibility rules, and locale-aware formatting",
        "compare_a": "naive positional or single-locale UI logic",
        "compare_b": "tree-aware, accessible, and locale-compliant UI logic",
        "compare_metrics": "accessibility/locale compliance rate, invalid-state count, and minimal state patch size",
    },
    "compilers_pl": {
        "context_lead": "A language toolchain pass must analyze or transform structured program representations for",
        "env_note": "Implement directly in standard-library Python operating on source strings, token streams, ASTs, or IR instructions with explicit source spans.",
        "stream_noun": "multi-pass source analysis pipeline",
        "stream_cap": "explicit nesting-depth limits, deterministic source-span ordering, and non-exponential parsing or analysis time",
        "refactor_smell": "evaluates expressions or emits target instructions directly inside the lexer/parser while discarding source spans on the first error",
        "refactor_goal": "separate lexing, immutable AST construction with spans, semantic checking, and lowering/evaluation into cleanly typed passes",
        "compare_a": "direct unoptimized AST interpretation",
        "compare_b": "simplified, optimized, or bytecode-lowered execution",
        "compare_metrics": "observable output equivalence, step or instruction reduction, and diagnostic span precision on invalid programs",
    },
    "distributed_systems": {
        "context_lead": "A distributed coordination simulator must reason accurately about partial failure, delays, and replication for",
        "env_note": "Simulate nodes, clocks, message queues, partitions, and crashes deterministically in standard-library Python with a seeded scheduler; no live cluster is required.",
        "stream_noun": "adversarial network-schedule replay",
        "stream_cap": "bounded message and log buffers per node, explicit partition/drop/reorder schedules, and reproducible seeds",
        "refactor_smell": "couples cluster transport queues directly with node state transitions and assumes synchronized wall clocks across peers",
        "refactor_goal": "isolate pure per-node deterministic state machines from an injectable simulated network and clock harness",
        "compare_a": "uncoordinated or optimistic single-node replica behavior under partition",
        "compare_b": "quorum-coordinated, lease-fenced, or convergent protocol behavior",
        "compare_metrics": "safety violations (split-brain or stale writes), availability under minority partition, and convergence message count",
    },
    "devops_sre_cloud": {
        "context_lead": "An infrastructure automation or reliability tool must make safe operational decisions for",
        "env_note": "Standard-library Python operating on declarative manifests, event timelines, metric series, or simulated worker pools; no live cloud account is required.",
        "stream_noun": "continuous telemetry and deployment event stream",
        "stream_cap": "bounded sliding windows, explicit blast-radius or concurrency budgets, and dry-run planning without destructive mutations",
        "refactor_smell": "applies infrastructure mutations directly while parsing manifests, leaving partial rollouts unrecorded and unsafe to retry",
        "refactor_goal": "separate manifest parsing, pure plan/diff calculation, safety-invariant checks, and idempotent rollout simulation",
        "compare_a": "unthrottled immediate rollout or static-threshold alerting",
        "compare_b": "budget-bounded, hysteresis-guarded, or canary-gated operational control",
        "compare_metrics": "availability floor during rollout, flapping/false-alarm count, recovery duration, and wasted work under faults",
    },
    "ml_graphics_embedded_formal": {
        "context_lead": "A specialized technical computing subsystem requires exact, reproducible behavior for",
        "env_note": "Pure standard-library Python (or deterministic pure-Python numerical/geometric/logical models) with explicit seeds where randomness applies; no GPU or hardware peripherals are required.",
        "stream_noun": "bounded iterative or real-time evaluation trace",
        "stream_cap": "explicit iteration, memory, or tick budgets, deterministic tie-breaking or seeds, and clean handling of degenerate inputs",
        "refactor_smell": "hardcodes domain parameters inline and mixes preprocessing, core computation, and scoring so intermediate states cannot be verified",
        "refactor_goal": "separate parameter validation, pure domain transformation or step logic, and reproducible evaluation reporting",
        "compare_a": "a simple uncalibrated, greedy, or unfiltered baseline method",
        "compare_b": "the structured, constrained, or filtered domain method",
        "compare_metrics": "objective accuracy or quality metric, invariant violation count, and step or resource efficiency on deterministic fixtures",
    },
    "search_data_pipelines": {
        "context_lead": "A data processing, indexing, or information-retrieval pipeline requires deterministic semantics for",
        "env_note": "Standard-library Python operating over structured records, documents, and simulated watermarks in memory; no external cluster or search server is required.",
        "stream_noun": "bounded watermark-driven event or document stream",
        "stream_cap": "explicit memory/checkpoint budgets, deterministic late-record handling, and chunk-invariant output parity",
        "refactor_smell": "couples raw ingestion, normalization, indexing/aggregation, and ranking inside one stateful pass that cannot replay checkpoints cleanly",
        "refactor_goal": "separate schema validation, pure transformation/indexing stages, and deterministic query or checkpoint orchestration",
        "compare_a": "a full-recompute or unindexed linear baseline",
        "compare_b": "the incremental, checkpointed, or relevance-diversified pipeline",
        "compare_metrics": "result quality or exactness, peak memory state, and recomputation work per incremental update",
    },
    "ai_agents_ml": {
        "context_lead": "A reproducible machine-learning or tool-using AI workflow requires strict evaluation, provenance, and safety boundaries for",
        "env_note": "Deterministic standard-library Python using explicit random seeds, stubbed model/tool responses, and pure-Python math; no external API keys or GPUs are required.",
        "stream_noun": "budget-bounded inference, evaluation, or tool-call trace",
        "stream_cap": "explicit token, step, and latency budgets, strict provenance separation, and fail-safe degradation on budget exhaustion",
        "refactor_smell": "entangles feature/prompt assembly, untrusted context ingestion, model/tool invocation, and policy checks inside one opaque loop",
        "refactor_goal": "isolate data/prompt normalization, pure scoring or policy gates, sandboxed tool dispatch, and reproducible evaluation reporting",
        "compare_a": "an unguarded or uncalibrated heuristic baseline",
        "compare_b": "the leakage-safe, calibrated, or policy-enforced workflow",
        "compare_metrics": "subgroup/cost-weighted quality metrics, safety or leakage violations caught, and budget efficiency across seeded fixtures",
    },
    "games_scheduling_planning": {
        "context_lead": "A deterministic planning, scheduling, or interactive simulation engine must uphold strict temporal and resource rules for",
        "env_note": "Standard-library Python with injectable virtual clocks, explicit seeds, and deterministic tie-breaking; no graphics runtime or external solver is required.",
        "stream_noun": "fixed-step simulation or incremental booking/plan event stream",
        "stream_cap": "bounded lookahead or event queues, machine-speed-independent virtual ticks, and conflict-free state transitions",
        "refactor_smell": "mixes legality validation, clock progression, state mutation, and notification/replay emission in a single mutable loop",
        "refactor_goal": "decouple constraint/rule validation, pure state-transition logic, and replayable event/notification emission",
        "compare_a": "a greedy first-available or unpruned baseline policy",
        "compare_b": "the constraint-aware, fairness-guided, or lookahead policy",
        "compare_metrics": "constraint satisfaction, objective quality or fairness gap, and state evaluations across normal and adversarial schedules",
    },
    "media_geometry_dsp": {
        "context_lead": "A graphics, computational geometry, vision, or digital signal processing module requires exact numerical and spatial guarantees for",
        "env_note": "Pure standard-library Python operating on explicit grids, sample buffers, byte chunks, or exact rational/floating-point coordinates; no external media libraries are required.",
        "stream_noun": "chunked frame, tile, or sample-block stream",
        "stream_cap": "bounded tile or ring-buffer memory, glitch-free block boundaries, and repeatable cross-platform output",
        "refactor_smell": "combines header/coordinate parsing, boundary clamping, core geometric or signal math, and output encoding in one monolithic routine",
        "refactor_goal": "separate coordinate/header validation, pure spatial or signal kernels, and deterministic output serialization",
        "compare_a": "a nearest-neighbor, floating-point-naive, or brute-force spatial baseline",
        "compare_b": "the exact-predicate, anti-aliased, indexed, or windowed kernel",
        "compare_metrics": "PSNR/residual error, degeneracy robustness on collinear/boundary cases, and per-frame operation count",
    },
    "embedded_iot_robotics": {
        "context_lead": "A safety-critical embedded, IoT, or control-systems simulator must enforce deterministic timing and fail-safe invariants for",
        "env_note": "Model sensors, actuators, flash pages, buses, and monotonic ticks deterministically in standard-library Python; physical hardware is not required.",
        "stream_noun": "monotonic-tick sensor, command, and fault-injection trace",
        "stream_cap": "fixed ring-buffer or flash-sector budgets, zero dynamic-allocation drift, and immediate fail-safe interlock transitions",
        "refactor_smell": "couples raw register/frame decoding, calibration math, control-loop state, and safety-interlock overrides in shared globals",
        "refactor_goal": "isolate frame decoding, pure calibration and control laws, and independent fail-safe supervisor state machines",
        "compare_a": "an unfiltered open-loop or static-polling baseline",
        "compare_b": "the calibrated, filtered, power/deadline-aware closed-loop controller",
        "compare_metrics": "safety-interlock compliance, tracking/calibration error, deadline miss count, and energy/buffer utilization under injected faults",
    },
}


LENS_TITLE_PATTERNS: dict[int, tuple[str, ...]] = {
    0: (
        "Build {a_name}",
        "Implement {a_name}",
        "Design {a_name}",
        "Construct {a_name}",
        "Create {a_name}",
        "Engineer {a_name}",
    ),
    1: (
        "Harden {a_name} Against Malformed Inputs",
        "Validate Untrusted Inputs for {a_name}",
        "Enforce Strict Input Boundaries in {a_name}",
        "Reject Invalid Payloads in {a_name}",
        "Guard {a_name} Against Boundary Violations",
        "Build a Strict Validator for {a_name}",
    ),
    2: (
        "Diagnose and Fix a Defect in {a_name}",
        "Reproduce and Repair a Logic Bug in {a_name}",
        "Investigate a Failure Case in {a_name}",
        "Track Down an Edge-Case Fault in {a_name}",
        "Debug Broken Behavior in {a_name}",
        "Eliminate a Silent Failure in {a_name}",
    ),
    3: (
        "Audit Execution Records for {a_name}",
        "Verify Output Invariants of {a_name}",
        "Build an Independent Checker for {a_name}",
        "Validate Historical Traces of {a_name}",
        "Inspect Claimed Results from {a_name}",
        "Check Specification Conformance of {a_name}",
    ),
    4: (
        "Scale {a_name} for Bounded Streaming Inputs",
        "Process Incremental Batches with {a_name}",
        "Run {a_name} Under Explicit Resource Caps",
        "Support Chunked Execution in {a_name}",
        "Adapt {a_name} for Bounded-Memory Processing",
        "Build an Incremental Processor for {a_name}",
    ),
    5: (
        "Extend {a_name} with Interacting Rules",
        "Add Composed Policy Support to {a_name}",
        "Upgrade {a_name} with Multi-Rule Behavior",
        "Expand {a_name} for Coupled Requirements",
        "Integrate Extended Constraints into {a_name}",
        "Evolve {a_name} with an Interacting Capability",
    ),
    6: (
        "Refactor {a_name} into Composable Stages",
        "Decouple and Modularize {a_name}",
        "Restructure a Tangled {name_tc} Without Drift",
        "Isolate Pure Logic Inside {a_name}",
        "Decompose {a_name} for Independent Testing",
        "Separate Validation and Core Logic in {a_name}",
    ),
    7: (
        "Compare Two Strategies for {a_name}",
        "Evaluate Trade-Offs in {a_name}",
        "Benchmark Alternative Policies for {a_name}",
        "Contrast Baseline and Extended {name_tc} Behavior",
        "Analyze Policy Differences in {a_name}",
        "Measure Strategy Trade-Offs for {a_name}",
    ),
}


def make_title(spec: MechanismSpec, lens: int) -> str:
    name_tc = title_case_phrase(spec.name)
    a_name = f"{article(spec.name)} {name_tc}"
    pat = pick(f"{spec.slug}:title:{lens}", LENS_TITLE_PATTERNS[lens])
    return cap_first(pat.format(a_name=a_name, name_tc=name_tc))


def synthesize_problem(spec: MechanismSpec, lens: int) -> dict:
    """Synthesize one self-contained, spoiler-free problem record."""
    prof = FAMILY_PROFILES[spec.family]
    diff_idx = TIER_LENS_DIFFICULTY[spec.tier][lens]
    difficulty = DIFFICULTIES[diff_idx]
    complexity = spec.tier * 1.0 + (spec.sub / 10.0) * 0.65 + LENS_COMPLEXITY_OFFSET[lens] * 0.45

    title = make_title(spec, lens)
    a_name = a_an(spec.name)
    io_m = strip_dot(spec.io_model)
    rule_s = strip_dot(spec.core_rule)
    check_s = strip_dot(spec.core_check)
    edges_s = strip_dot(spec.edge_cases)
    bug_cause, bug_example = split_pair(spec.bug_fact)
    ext_rule, ext_example = split_pair(spec.ext_fact)
    base_concepts = [c.strip().rstrip(".") for c in spec.concepts.split(",") if c.strip()]

    if lens == 0:
        problem = pick(f"{spec.slug}:p0", (
            f"{prof['context_lead']} {a_name}. Callers supply {io_m} and require exact, repeatable behavior without ad-hoc workarounds.",
            f"A software component needs {a_name} operating over {io_m}. Downstream workflows depend on consistent results and unambiguous handling of corner cases.",
            f"Teams maintaining a system that handles {io_m} need {a_name} whose output is fully specified and deterministic across runs.",
            f"To replace fragile ad-hoc scripts processing {io_m}, your team needs a clean, standalone implementation of {a_name}.",
        ))
        objective = pick(f"{spec.slug}:o0", (
            f"Design and implement {a_name} with a clear, deterministic input-output contract.",
            f"Build {a_name} from scratch so every valid input produces a verifiable, repeatable result.",
            f"Create a standalone implementation of {a_name} that enforces the exact specification.",
        ))
        requirements = (
            f"Accept {io_m}. {clean_sentence(rule_s)} "
            f"Return structured, deterministic outputs without mutating caller-owned input objects, and signal explicit errors when preconditions are violated."
        )
        constraints = (
            f"{prof['env_note']} "
            f"Tie-breaking and output ordering must be deterministic so repeated calls on equal inputs return identical results."
        )
        acceptance = (
            f"{clean_sentence(check_s)} "
            f"Invoking the implementation repeatedly on identical inputs returns identical results and leaves input structures unchanged."
        )
        important_cases = f"{cap_first(edges_s)}."
        concepts = base_concepts

    elif lens == 1:
        if diff_idx <= 1:
            problem = pick(f"{spec.slug}:p1b", (
                f"Unclean external data is reaching {a_name}, where malformed fields, wrong types, or out-of-range values can cause silent errors. Inputs should follow {io_m}, but bad records must be rejected explicitly.",
                f"Callers frequently pass incomplete or mistyped values into {a_name} expecting {io_m}. Accepting bad data silently leads to confusing downstream failures.",
                f"Before running the core rules of {a_name} on {io_m}, the system must catch invalid types, missing attributes, and boundary violations with clear diagnostics.",
            ))
            objective = f"Build a strictly validated implementation of {a_name} that rejects bad inputs with specific reasons while preserving valid behavior."
            requirements = (
                f"Validate every field of {io_m} before evaluating the core rule ({rule_s}). "
                f"Reject wrong types (including booleans supplied where integers are expected), missing required fields, and out-of-range or contradictory values with structured diagnostics identifying the offending field or index. "
                f"Process conforming inputs strictly according to the core specification."
            )
            constraints = (
                f"{prof['env_note']} "
                f"Do not silently coerce ambiguous values, and guarantee that a rejected input leaves any existing state untouched."
            )
            acceptance = (
                f"Valid inputs still satisfy the baseline contract: {clean_sentence(check_s)} "
                f"Passing a boolean for an integer field, a missing required element, or an out-of-range value returns a deterministic error without mutating state."
            )
            important_cases = f"Boolean passed as integer; empty or missing fields; {edges_s}."
            concepts = base_concepts + ["input validation", "error diagnostics"]
        else:
            problem = pick(f"{spec.slug}:p1a", (
                f"An untrusted caller boundary feeds raw payloads matching {io_m} into {a_name}. Silent coercion, partial state mutation, or adversarial inputs can compromise correctness.",
                f"When {a_name} accepts {io_m} across a trust boundary, malformed structures and contradictory fields must fail closed rather than degrade into undefined behavior.",
                f"Production incidents in {a_name} have stemmed from poorly validated {io_m} records slipping past permissive checks and leaving state half-updated.",
            ))
            objective = f"Harden {a_name} with fail-closed validation, atomic error handling, and precise rejection reporting."
            requirements = (
                f"Enforce strict type, range, and structural invariants across {io_m} before executing the core rule ({rule_s}). "
                f"Reject malformed, contradictory, or boundary-abusive inputs with deterministic error codes and exact field or byte/index locations while guaranteeing zero partial side effects."
            )
            constraints = (
                f"{prof['env_note']} "
                f"Reject booleans as integers, non-finite floats (NaN/infinity), and ambiguous implicit coercions. Failed calls must leave prior state completely unchanged."
            )
            acceptance = (
                f"Conforming inputs satisfy: {clean_sentence(check_s)} "
                f"Malformed, contradictory, or out-of-bounds payloads fail closed with exact diagnostic locations and preserve prior state intact."
            )
            important_cases = f"Contradictory fields; type confusion (bool vs int, non-finite floats); {edges_s}."
            concepts = base_concepts + ["defensive validation", "fail-closed boundaries"]

    elif lens == 2:
        problem = pick(f"{spec.slug}:p2", (
            f"An existing implementation of {a_name} over {io_m} passes basic happy-path tests but fails on real inputs. Triage identifies a specific defect: {bug_cause}.",
            f"Users report subtle wrong outputs from {a_name} when processing {io_m}. Inspection reveals the defective logic: {bug_cause}.",
            f"A production regression in {a_name} handling {io_m} has been traced to an incorrect rule: {bug_cause}.",
        ))
        objective = f"Reproduce the failure deterministically, explain why the faulty rule violates the contract, and implement a fixed version of {a_name} with regression tests."
        requirements = (
            f"Build a minimal deterministic reproduction demonstrating the faulty behavior ({bug_cause}"
            + (f", illustrated by {bug_example}" if bug_example else "")
            + f"). Then implement the specification-compliant behavior over {io_m}: {clean_sentence(rule_s)} "
            f"Verify that the failing case and adjacent boundary cases are fixed without breaking valid baseline inputs."
        )
        constraints = (
            f"{prof['env_note']} "
            f"Tests must deterministically demonstrate both the failure of the defective rule and the passing behavior of the corrected implementation."
        )
        acceptance = (
            (f"The reported failure ({bug_example}) reproduces against the buggy logic and yields the specification-compliant result after the fix. " if bug_example else "")
            + f"Valid baseline behavior holds: {clean_sentence(check_s)}"
        )
        important_cases = f"Minimal reproduction of the faulty rule; nearby boundary cases; {edges_s}."
        concepts = base_concepts + ["debugging", "root-cause analysis", "regression testing"]

    elif lens == 3:
        problem = pick(f"{spec.slug}:p3", (
            f"Operators running {a_name} on {io_m} need an independent auditor to verify whether historical outputs or execution logs actually obey the contract, catching flaws such as {bug_cause}.",
            f"A system emits recorded traces of inputs and claimed results for {a_name} ({io_m}). Before trusting downstream summaries, an independent checker must confirm every invariant.",
            f"To detect silent regressions like {bug_cause} in {a_name}, engineering needs a read-only verifier that audits logged runs over {io_m}.",
        ))
        objective = f"Build a non-destructive trace auditor and invariant verifier for recorded runs of {a_name}."
        requirements = (
            f"Accept a sequence of logged inputs and claimed outcomes matching {io_m} without mutating the supplied history. "
            f"Check every entry against the specification ({rule_s}), report overall conformance, and list every violation in deterministic order with its zero-based index, offending witness, and violated rule."
        )
        constraints = (
            f"{prof['env_note']} "
            f"Auditing must be read-only and deterministic: auditing the same log twice produces identical reports and never alters the input."
        )
        acceptance = (
            f"A conforming trace matching ({check_s}) passes with zero violations. "
            + (f"A corrupted trace containing ({bug_example}) is flagged at its exact index with an explicit invariant breach."
               if bug_example else
               f"A trace exhibiting ({bug_cause}) is flagged at its exact index with an explicit invariant breach.")
        )
        important_cases = f"Empty trace; multiple distinct violations in one run; violation on the final record; {edges_s}."
        concepts = base_concepts + ["invariant verification", "auditing", "trace analysis"]

    elif lens == 4:
        problem = pick(f"{spec.slug}:p4", (
            f"Single-record execution of {a_name} does not suffice when inputs arrive as a {prof['stream_noun']} of {io_m}. Unbounded buffering or chunk-sensitive logic can cause memory exhaustion or inconsistent outputs.",
            f"Workloads for {a_name} now arrive incrementally as a {prof['stream_noun']} shaped like {io_m}, requiring strict resource caps and chunk-invariant results.",
            f"To process larger volumes of {io_m} predictably, {a_name} must operate incrementally over a {prof['stream_noun']} without holding unbounded history in memory.",
        ))
        objective = f"Implement a bounded, deterministic incremental processor for {a_name} over streams or batches."
        requirements = (
            f"Process a {prof['stream_noun']} of {io_m} enforcing {prof['stream_cap']} while preserving the core contract ({rule_s}). "
            f"Emit deterministic outputs along with run statistics (processed count, accepted/rejected totals, and peak buffered state), handling cap breaches cleanly without corrupting prior state."
        )
        constraints = (
            f"{prof['env_note']} "
            f"Buffered working state must stay within the configured limit; splitting identical logical input across different chunk or batch sizes must yield identical results."
        )
        acceptance = (
            f"Processing the baseline case ({check_s}) incrementally produces exact parity with single-shot execution. "
            f"Exceeding the configured limit triggers the documented deterministic rejection, eviction, or backpressure behavior without losing previously accepted records."
        )
        important_cases = f"Empty input sequence; capacity or chunk size of 1; exact cap boundary; split across chunk boundaries; {edges_s}."
        concepts = base_concepts + ["bounded resources", "incremental processing", "determinism"]

    elif lens == 5:
        problem = pick(f"{spec.slug}:p5", (
            f"Requirements for {a_name} over {io_m} have grown to include an interacting rule: {ext_rule}. Adding this rule carelessly risks breaking baseline behavior or leaving rule precedence ambiguous.",
            f"Existing callers of {a_name} rely on its baseline contract over {io_m}, while new workflows require an additional interacting constraint: {ext_rule}.",
            f"A single-rule implementation of {a_name} over {io_m} must now combine its original semantics with {ext_rule} under explicit, conflict-free precedence.",
        ))
        objective = f"Extend {a_name} so its baseline rules and the new interacting requirement compose cleanly with explicit precedence."
        requirements = (
            f"Maintain the core contract over {io_m} ({rule_s}) and integrate the additional capability: {clean_sentence(ext_rule)} "
            f"Specify and enforce deterministic precedence whenever rules interact, and report which rule produced any rejection, override, or special outcome."
        )
        constraints = (
            f"{prof['env_note']} "
            f"With the extension configured to its neutral default, observable results must remain strictly identical to the baseline contract."
        )
        acceptance = (
            f"Baseline compatibility holds: {clean_sentence(check_s)} "
            + (f"Extended capability holds: {clean_sentence(ext_example)}"
               if ext_example else
               f"Inputs exercising ({ext_rule}) obey the documented rule precedence deterministically.")
        )
        important_cases = f"Neutral default equivalence; interacting boundary conditions between baseline and extension; {edges_s}."
        concepts = base_concepts + ["interacting requirements", "rule precedence", "extensibility"]

    elif lens == 6:
        problem = pick(f"{spec.slug}:p6", (
            f"A working prototype of {a_name} processing {io_m} has grown brittle because it {prof['refactor_smell']}. Even minor edits now risk unintended regressions.",
            f"Maintainers hesitate to modify {a_name} ({io_m}) because the current implementation {prof['refactor_smell']}, making isolated unit testing nearly impossible.",
            f"Technical debt in {a_name} over {io_m} slows every change: the code {prof['refactor_smell']}.",
        ))
        objective = f"Refactor {a_name} to {prof['refactor_goal']} while guaranteeing exact observable parity."
        requirements = (
            f"Structure {a_name} over {io_m} into clean, independently testable stages implementing the exact contract ({rule_s}). "
            f"Eliminate hidden global or cross-call mutable state, inject policies, clocks, or I/O dependencies explicitly, and verify via automated parity tests that valid, boundary, and error results match the baseline identically."
        )
        constraints = (
            f"{prof['env_note']} "
            f"Preserve all external semantics, error behaviors, and deterministic tie-breaking; each extracted stage must be verifiable in isolation."
        )
        acceptance = (
            f"End-to-end execution preserves the baseline contract: {clean_sentence(check_s)} "
            f"Each decomposed stage passes standalone tests independently, and repeated runs exhibit zero cross-call state leakage."
        )
        important_cases = f"Repeated calls checking for hidden state leakage; error propagation between stages; {edges_s}."
        concepts = base_concepts + ["refactoring", "modularity", "separation of concerns", "parity testing"]

    else:
        problem = pick(f"{spec.slug}:p7", (
            f"Engineers choosing a production design for {a_name} over {io_m} must weigh {prof['compare_a']} against {prof['compare_b']}. Guessing without reproducible workloads risks hidden regressions.",
            f"Two candidate approaches exist for {a_name} ({io_m}): {prof['compare_a']} versus {prof['compare_b']}. The team needs objective evidence across normal and adversarial cases.",
            f"Before committing to an architecture for {a_name} handling {io_m}, compare {prof['compare_a']} and {prof['compare_b']} on deterministic workloads.",
        ))
        objective = f"Implement both candidate approaches for {a_name} and build a reproducible harness comparing their behavior and trade-offs."
        requirements = (
            f"Implement both {prof['compare_a']} (following the core contract: {rule_s}) and {prof['compare_b']}"
            + (f" (incorporating: {ext_rule})" if ext_rule else "")
            + f" over a shared deterministic suite of normal, boundary, and worst-case workloads shaped like {io_m}. "
            f"Generate a structured report measuring {prof['compare_metrics']} and highlighting concrete inputs where the two approaches diverge."
        )
        constraints = (
            f"{prof['env_note']} "
            f"All workloads must be generated from explicit fixtures or fixed seeds so repeated evaluations yield identical comparison reports."
        )
        acceptance = (
            f"On standard baseline fixtures ({check_s}), both approaches satisfy their stated contracts. "
            f"On boundary and stress fixtures, the harness reproducibly reports measurable differences in {prof['compare_metrics']}"
            + (f" and verifies ({ext_example})." if ext_example else ".")
        )
        important_cases = f"Empty workload; baseline parity fixture; skewed or adversarial workload; {edges_s}."
        concepts = base_concepts + ["trade-off analysis", "experimental evaluation", "reproducible workloads"]

    seen_c: set[str] = set()
    uniq_c: list[str] = []
    for c in concepts:
        low = c.lower()
        if low not in seen_c:
            seen_c.add(low)
            uniq_c.append(c)
    concepts_str = ", ".join(uniq_c) + "."

    return {
        "slug": f"{spec.slug}__l{lens}",
        "mech_slug": spec.slug,
        "domain": spec.domain,
        "family": spec.family,
        "lens": lens,
        "tier_idx": diff_idx,
        "complexity": complexity,
        "title": title,
        "difficulty": difficulty,
        "problem": problem,
        "objective": objective,
        "requirements": requirements,
        "constraints": constraints,
        "acceptance": acceptance,
        "important_cases": important_cases,
        "concepts": concepts_str,
    }


def make_specs(raw_items: Iterable[tuple], domain: str) -> list[MechanismSpec]:
    """Validate and convert raw 12-tuple entries into MechanismSpec records."""
    out: list[MechanismSpec] = []
    seen: set[str] = set()
    for idx, item in enumerate(raw_items):
        if len(item) != 12:
            raise ValueError(f"{domain}[{idx}] expected 12 fields, got {len(item)}: {item[:2]}")
        (slug, name, family, tier, sub, io_model, core_rule, core_check,
         edge_cases, bug_fact, ext_fact, concepts) = item
        if slug in seen:
            raise ValueError(f"Duplicate slug in {domain}: {slug}")
        seen.add(slug)
        if family not in FAMILY_PROFILES:
            raise ValueError(f"Unknown family {family!r} in {domain}/{slug}")
        if tier not in (0, 1, 2, 3, 4):
            raise ValueError(f"Invalid tier {tier!r} in {domain}/{slug}")
        if not (1 <= sub <= 9):
            raise ValueError(f"Invalid sub {sub!r} in {domain}/{slug}")
        for fname, val in [
            ("name", name), ("io_model", io_model), ("core_rule", core_rule),
            ("core_check", core_check), ("edge_cases", edge_cases),
            ("bug_fact", bug_fact), ("ext_fact", ext_fact), ("concepts", concepts),
        ]:
            if not isinstance(val, str) or len(val.strip()) < 8:
                raise ValueError(f"Short/empty {fname} in {domain}/{slug}: {val!r}")
        out.append(MechanismSpec(
            slug=slug, name=name.strip(), family=family, domain=domain,
            tier=tier, sub=sub, io_model=io_model.strip(),
            core_rule=core_rule.strip(), core_check=core_check.strip(),
            edge_cases=edge_cases.strip(), bug_fact=bug_fact.strip(),
            ext_fact=ext_fact.strip(), concepts=concepts.strip(),
        ))
    return out
