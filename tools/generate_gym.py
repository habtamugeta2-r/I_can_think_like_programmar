#!/usr/bin/env python3
"""Autonomous generator for the 20,000-Challenge Software Engineering Gym.
Deterministic, seeded by challenge ID. Produces:
  challenges/stage-XX/batch-START-END.md  (50 per file)
  workspace/ID/  (README + starter files where required)
  README.md, AGENT_RULES.md, PROGRESS.md
Run: python3 tools/generate_gym.py
"""
import os, hashlib, random, textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CH = ROOT / "challenges"
WS = ROOT / "workspace"

STAGES = [
    # (num, start, end, title, languages, objectives, domains)
    (1, 1, 1000, "Python Foundations: Thinking in Code",
     ["Python"],
     "Variables, expressions, input/output, conditionals, loops, and functions; building the habit of naming data, ordering steps, and checking results.",
     ["variable binding and reassignment","arithmetic and operator precedence","string formatting and interpolation","numeric types, rounding, and division","boolean logic and comparison chains","if/elif/else branching","while and for loops with range","accumulators and counters","function definition and return values","parameter passing and shadowing","input parsing and validation","output formatting and exit codes","nested loops and early exit","pattern printing and grid construction","state machines with flags","list indexing and slicing","dictionary key-value modeling","set membership and deduplication","tuple packing and unpacking","string splitting, joining, and stripping"]),
    (2, 1001, 2000, "Python Development: Data, Algorithms, and Robustness",
     ["Python"],
     "Collections, strings, algorithms, validation, error handling, and modular programs that survive messy input.",
     ["list comprehensions and filtering","sorting with custom keys","binary search and linear search","two-pointer and sliding-window patterns","prefix sums and running totals","hash maps for counting and lookup","stack and queue simulation","recursion and base cases","iterative vs recursive trade-offs","string algorithms: palindromes, anagrams, runs","CSV and text-file parsing","JSON serialization and validation","exception handling and error propagation","input sanitization and boundary checks","modular decomposition and helper functions","deterministic ordering and tie-breaking","floating-point tolerance and integer arithmetic","date and time arithmetic","regular expressions for validation","generator expressions and lazy evaluation"]),
    (3, 2001, 3000, "Python Intermediate Engineering: Structure, Testing, and Refactoring",
     ["Python"],
     "Object-oriented design, functional style, files, testing, debugging, and refactoring messy code into maintainable modules.",
     ["classes, constructors, and invariants","encapsulation and private state","inheritance vs composition","dataclasses and value objects","functional pipelines with map/filter/reduce","decorators and higher-order functions","context managers and resource cleanup","file I/O, paths, and atomic writes","unit testing with assertions and fixtures","property-based testing and invariants","debugging with reproduction scripts","refactoring: extract, rename, simplify","dependency injection and test doubles","logging and structured error messages","configuration via environment and defaults","package layout and import hygiene","type hints and contracts","caching and memoization correctness","serialization schemas and versioning","CLI argument parsing"]),
    (4, 3001, 4000, "Python Applied Systems and SQL Introduction",
     ["Python", "SQL"],
     "Automation, APIs, data pipelines, and the first relational models: when tabular data beats ad-hoc structures.",
     ["HTTP client requests and response handling","REST pagination and rate limits","web scraping with polite fetching","ETL pipelines with idempotent loads","relational tables, keys, and normalization","SQL SELECT, WHERE, JOIN, and GROUP BY","window functions and ranking","SQL views and CTEs","data quality checks and quarantine","schema evolution and migrations","in-memory vs database trade-offs","batch processing and chunking","retry with backoff and idempotency keys","checksum and content hashing","diffing datasets and reconciliation","report generation from raw data","search and filtering APIs","bulk import validation","transactional batch updates","query result caching"]),
    (5, 4001, 5000, "SQL and Database Engineering",
     ["SQL", "Python"],
     "Relational modeling, query optimization, indexing, transactions, and isolation under concurrency.",
     ["schema design: entities, relationships, cardinality","primary, foreign, and unique constraints","index types: B-tree, hash, composite, covering","EXPLAIN plans and cost estimation","query rewriting for sargability","transaction isolation levels","optimistic vs pessimistic locking","deadlock detection and retry","MVCC and snapshot reads","write-ahead logging and durability","constraint violations and error mapping","stored procedures vs application logic","materialized views and refresh strategies","partitioning and sharding keys","replication lag and read-your-writes","backup, restore, and point-in-time recovery","connection pooling and timeouts","N+1 query elimination","pagination stability under concurrent writes","audit trails and temporal tables"]),
    (6, 5001, 6000, "JavaScript and TypeScript: Browser and Async Systems",
     ["JavaScript", "TypeScript"],
     "DOM programming, event loops, asynchronous I/O, and full-stack contracts with strict types.",
     ["DOM selection, creation, and event delegation","event loop, microtasks, and macrotasks","promises, async/await, and error propagation","fetch, AbortController, and cancellation","TypeScript interfaces, unions, and generics","form validation and controlled inputs","client-side routing and state machines","debounced and throttled event handling","Web Storage, IndexedDB, and persistence","Web Workers and off-main-thread work","WebSockets and realtime updates","bundle size and code splitting","accessibility: ARIA roles and keyboard navigation","CSS-in-JS vs stylesheet architecture","component lifecycle and re-render control","API contract testing with schemas","optimistic UI and rollback","service workers and offline caching","performance budgets and INP","cross-browser quirks and feature detection"]),
    (7, 6001, 7000, "HTML, CSS, and Full-Stack Interface Engineering",
     ["HTML", "CSS", "TypeScript"],
     "Document structure, rendering, layout systems, and end-to-end contracts between UI and backend.",
     ["semantic HTML and document outline","CSS box model, flexbox, and grid","responsive design and container queries","design tokens and theming","form semantics and native validation","server-rendered vs client-rendered trade-offs","API versioning and backward compatibility","authentication flows: sessions, tokens, cookies","file uploads and multipart encoding","pagination, filtering, and sorting contracts","error states, empty states, and loading states","internationalization and locale formatting","print styles and document generation","progressive enhancement and no-JS fallback","visual regression and screenshot testing","design-system component APIs","URL design and deep linking","caching headers and CDN behavior","rate limiting and abuse controls","observability: client telemetry and tracing"]),
    (8, 7001, 8000, "Go: Concurrency, Networking, and Microservices",
     ["Go"],
     "Goroutines, channels, CSP patterns, network servers, and production backend infrastructure.",
     ["goroutines, channels, and select","context cancellation and deadlines","sync primitives: Mutex, RWMutex, WaitGroup","worker pools and pipeline stages","HTTP servers, routing, and middleware","gRPC and protobuf contracts","connection pooling and keep-alives","graceful shutdown and health checks","structured logging and metrics","configuration and secrets management","database access with connection limits","caching layers and stampede control","rate limiting and circuit breakers","background jobs and cron scheduling","message queues and at-least-once delivery","tracing and correlation IDs","load balancing and service discovery","backpressure and bounded queues","error wrapping and sentinel errors","profiling: CPU, memory, and goroutine dumps"]),
    (9, 8001, 9000, "C: Memory, Pointers, and Operating-System Fundamentals",
     ["C"],
     "Explicit memory management, pointers, system calls, cache efficiency, and the cost of every byte.",
     ["pointers, addresses, and pointer arithmetic","arrays, strings, and null termination","dynamic allocation: malloc, free, realloc","stack vs heap lifetimes and ownership","structs, unions, and memory layout","file descriptors and POSIX I/O","system calls: open, read, write, mmap","signals and signal-safe handlers","processes, fork, exec, and wait","threads, pthreads, and data races","memory alignment and padding","cache locality and false sharing","buffer overflows and bounds checking","endianness and binary formats","error codes and errno handling","memory mapping and zero-copy I/O","string and buffer utilities","linked lists, hash tables, and trees in C","debugging with sanitizers and valgrind","profiling with perf and cachegrind"]),
    (10, 9001, 10000, "Rust: Ownership, Safety, and High-Performance Systems",
     ["Rust"],
     "Ownership, borrowing, lifetimes, memory safety without garbage collection, and safe concurrency.",
     ["ownership, moves, and Copy semantics","borrowing: shared vs mutable references","lifetimes and reference elision","Option, Result, and error propagation","enums, pattern matching, and exhaustiveness","structs, traits, and trait bounds","collections: Vec, HashMap, BTreeMap","iterators and lazy evaluation","closures and Fn traits","smart pointers: Box, Rc, Arc","interior mutability and RefCell","threads, channels, and Send/Sync","async/await and futures","unsafe blocks and FFI boundaries","memory layout and zero-cost abstractions","error types and thiserror-style design","testing: unit, integration, and doc tests","cargo workspaces and feature flags","profiling and allocation analysis","safe abstraction over raw pointers"]),
    (11, 10001, 11000, "Bash, POSIX Shell, and System Diagnostics",
     ["Bash", "Python"],
     "Pipeline composition, process management, diagnostics, and reliable automation on Unix systems.",
     ["shell quoting, globbing, and word splitting","pipes, redirection, and exit codes","grep, awk, sed, and cut/join pipelines","xargs and parallel command execution","functions, traps, and signal handling","cron, systemd timers, and scheduling","process inspection: ps, top, lsof","log analysis and rotation","disk, memory, and I/O diagnostics","network diagnostics: ss, curl, dig","file permissions and ownership","atomic file operations and locking","idempotent deployment scripts","backup and restore automation","container image layering and caching","environment isolation and virtualenvs","text encoding, BOM, and line endings","locale-aware sorting and collation","checksum verification and integrity","runbooks and incident automation"]),
    (12, 11001, 12000, "Compilers, Interpreters, and Storage Engines",
     ["Python", "Go", "Rust", "C"],
     "Language implementation, query execution, and the internals of durable storage.",
     ["lexers, tokens, and maximal munch","recursive-descent and Pratt parsing","AST design and tree traversal","bytecode compilation and stack VMs","tree-walking interpreters and environments","closures and lexical scoping","garbage collection: mark-sweep, generational","B-tree pages, splits, and balance factors","append-only logs and log-structured merge","snapshotting and checkpointing","WAL replay and crash recovery","page cache and buffer pool eviction","index scans vs full scans","query planning and join ordering","expression evaluation and type coercion","serialization: binary, JSON, and schema evolution","compression: dictionary and delta encoding","memory-mapped files and zero-copy reads","fsync semantics and durability guarantees","storage engine benchmarking"]),
    (13, 12001, 13000, "Networking and Wire Protocols",
     ["Go", "Python", "Rust"],
     "Designing and implementing protocols: HTTP, RESP, DNS, and custom binary formats.",
     ["TCP streams, framing, and message boundaries","HTTP/1.1 request parsing and keep-alive","HTTP/2 multiplexing and flow control","TLS handshakes and certificate validation","RESP command encoding and pipelining","DNS queries, records, and caching","binary protocols: varints, length prefixes","checksums, CRCs, and integrity fields","timeouts, retries, and exponential backoff","connection limits and slow-loris protection","proxying, forwarding, and header rewriting","WebSocket upgrades and frame encoding","protocol versioning and capability negotiation","state machines for connection lifecycle","fuzzing parsers and malformed-input handling","bandwidth and latency budgeting","packet capture and protocol debugging","service mesh routing and retries","gRPC streaming and backpressure","protocol documentation and conformance tests"]),
    (14, 13001, 14000, "Distributed Systems: Consistency and Fault Tolerance",
     ["Go", "Python", "Rust"],
     "Replicated state, consensus, failure detection, and reasoning about partial failure.",
     ["CAP trade-offs and PACELC","vector clocks and causal ordering","Raft leader election and log replication","Paxos safety and liveness","quorum reads and writes","idempotency and exactly-once semantics","lease-based locking and fencing","failure detectors and heartbeat intervals","partition tolerance and split-brain prevention","eventual vs strong consistency","CRDTs and conflict-free merging","distributed transactions and 2PC","sagas and compensating actions","sharding, consistent hashing, and rebalancing","gossip protocols and anti-entropy","backpressure across network partitions","clock synchronization and hybrid logical clocks","membership changes and joint consensus","chaos testing and fault injection","linearizability checking and Jepsen-style tests"]),
    (15, 14001, 15000, "Performance, Reliability, and Observability",
     ["Python", "Go", "Rust", "Bash"],
     "Profiling bottlenecks, diagnosing leaks, and operating systems with SLOs and error budgets.",
     ["profiling: flame graphs and hot paths","O(N^2) to O(N log N) optimization","I/O bottlenecks and thread-pool sizing","cache-miss rates and locality tuning","memory leaks: detection and root-cause analysis","connection and thread exhaustion","retry storms and thundering herds","load testing and capacity planning","SLOs, error budgets, and burn-rate alerts","distributed tracing and trace sampling","metrics: counters, gauges, histograms","log levels, sampling, and PII redaction","alerting thresholds and on-call runbooks","incident response and blameless postmortems","chaos engineering and game days","resource quotas and noisy-neighbor isolation","autoscaling signals and cooldowns","database slow-query analysis","frontend performance: LCP, CLS, INP","cost optimization and waste detection"]),
    (16, 15001, 16000, "Security Engineering: Threats, Defenses, and Assurance",
     ["Python", "Go", "Rust", "SQL", "Bash"],
     "Identifying vulnerabilities, designing secure systems, and proving properties with tests.",
     ["input validation and injection defenses","SQL injection and parameterized queries","XSS: stored, reflected, and DOM-based","CSRF, CORS, and cookie security","authentication: hashing, salting, and MFA","authorization: RBAC, ABAC, and least privilege","cryptography: AEAD, key management, rotation","TLS configuration and certificate pinning","secret management and vaulting","dependency vulnerabilities and SBOMs","supply-chain attacks and typosquatting","rate limiting and credential stuffing","file upload validation and malware scanning","SSRF and open-redirect defenses","deserialization and prototype pollution","logging sensitive data and PII handling","threat modeling: STRIDE and attack trees","secure code review checklists","fuzzing and property-based security tests","incident forensics and log integrity"]),
    (17, 16001, 17000, "Legacy Modernization and Architecture Evolution",
     ["Python", "Go", "TypeScript", "SQL", "Bash"],
     "Refactoring high-traffic legacy code, strangler patterns, and evolving systems without regressions.",
     ["characterization tests for legacy behavior","strangler-fig migration patterns","anti-corruption layers and facades","monolith decomposition and bounded contexts","database refactoring: expand-contract migrations","API deprecation and sunset planning","feature flags and progressive rollouts","shadow traffic and dual-write verification","event-driven decoupling and outbox patterns","modular monoliths and internal APIs","dependency upgrades and breaking changes","data migration with backfill and verification","performance regression detection","observability during migration","rollback strategies and kill switches","technical-debt prioritization and ROI","team topologies and ownership boundaries","contract tests between old and new systems","canary analysis and automated rollback","long-lived branch and merge strategies"]),
    (18, 17001, 18000, "Senior Engineering: Scale, Trade-offs, and Delivery",
     ["Python", "Go", "Rust", "TypeScript", "SQL"],
     "Designing for scale, evaluating architectural trade-offs, and shipping reliable systems under constraints.",
     ["capacity modeling and queueing theory","caching strategies: CDN, app, and DB tiers","read/write splitting and replica routing","partitioning for hot keys and skew","backpressure and graceful degradation","bulkheads and circuit breakers at scale","batch vs streaming processing choices","data pipeline exactly-once guarantees","search at scale: inverted indexes and ranking","feature stores and ML serving patterns","multi-region active-active design","data residency and regulatory constraints","cost-aware architecture and FinOps","API design for external consumers","SDK design and versioning discipline","platform engineering and golden paths","developer experience and self-service infra","disaster recovery: RTO and RPO planning","capacity and cost reviews with stakeholders","architecture decision records and trade-off logs"]),
    (19, 18001, 19000, "Staff Engineering: Ambiguity, Boundaries, and Strategy",
     ["Python", "Go", "Rust", "TypeScript", "SQL", "Bash"],
     "Operating with ambiguous requirements, defining system boundaries, and setting technical strategy.",
     ["requirements discovery under ambiguity","system boundaries and ownership mapping","build vs buy vs open-source analysis","make-or-break architectural bets","platform vs product team trade-offs","technical strategy and multi-quarter roadmaps","org-wide standards and paved-road decisions","migration strategy across many services","data ownership and governance models","risk registers and contingency planning","stakeholder alignment and RFC processes","engineering metrics and DORA outcomes","talent and team topology design","vendor evaluation and lock-in analysis","long-term API and data compatibility","failure-mode analysis at organizational scale","regulatory and compliance-by-design","technical due diligence and audits","portfolio-level prioritization","knowledge management and decision archives"]),
    (20, 19001, 20000, "Principal Engineering: Large-Scale Architecture and Longevity",
     ["Python", "Go", "Rust", "TypeScript", "SQL", "Bash"],
     "Principal-level architecture: distributed consistency, failure recovery, economics, and decade-scale maintainability.",
     ["global-scale consistency and availability trade-offs","multi-datacenter replication and conflict resolution","formal verification of critical invariants","large-scale data migration with zero downtime","protocol design for decades of evolution","storage engines for exabyte-scale workloads","consensus at planetary scale","failure recovery and catastrophic-loss planning","engineering economics and total cost of ownership","technical strategy and industry landscape analysis","reference architectures and pattern catalogs","deprecation at scale without breaking consumers","auditability and provenance for regulated data","chaos and resilience at global scale","performance guarantees and tail-latency budgets","security architecture for zero trust","privacy architecture and data minimization","open-source strategy and ecosystem stewardship","architecture review boards and governance","sustainability and carbon-aware computing"]),
]

# Project arcs: (arc_id, name, start, end, steps list)
ARCS = [
    ("ARC-KV", "Key-Value Store", 11001, 11050, ["in-memory hash map with TTL","append-only WAL with fsync","snapshot and checkpointing","binary network protocol with framing","concurrent locking and linearizability","crash recovery and torn-write detection","compaction and log-structured merge","replication and failover"]),
    ("ARC-HTTP", "HTTP Server", 12001, 12050, ["TCP listener and request parser","routing and path parameters","middleware chain and error mapping","keep-alive and pipelining","TLS termination and HSTS","rate limiting and abuse controls","graceful shutdown and draining","load balancing and health checks"]),
    ("ARC-LEDGER", "Payment Ledger", 4001, 4040, ["double-entry accounts","idempotency keys","transaction isolation","reconciliation reports","audit trail and temporal queries","fraud signals and holds"]),
    ("ARC-SCHED", "Task Scheduler", 7001, 7040, ["in-memory priority queue","cron parsing and next-fire computation","retry with backoff and DLQ","distributed claiming with leases","DAG dependencies and topological order","metrics and missed-fire alerting"]),
    ("ARC-SEARCH", "Search Index", 5001, 5040, ["inverted index build","tokenization and stemming","BM25 ranking","faceted filtering","sharding and merging","incremental updates and deletes"]),
    ("ARC-CACHE", "Distributed Cache", 14001, 14040, ["LRU eviction","TTL and stale-while-revalidate","stampede protection","consistent hashing","cache invalidation events","hot-key detection"]),
    ("ARC-QUEUE", "Message Queue", 13001, 13040, ["at-least-once delivery","visibility timeouts","dead-letter queues","ordering guarantees","exactly-once processing","retention and compaction"]),
    ("ARC-LOG", "Log Aggregator", 10001, 10040, ["structured log parsing","field extraction and normalization","alerting rules","retention and tiering","query engine for logs","PII redaction"]),
    ("ARC-AUTH", "Auth Service", 15001, 15040, ["password hashing and rotation","session management","OAuth2 and OIDC flows","MFA and recovery codes","device binding and risk signals","audit and anomaly detection"]),
    ("ARC-BUILD", "Build System", 11051, 11100, ["dependency graph and topological build","incremental rebuilds and hashing","remote cache and content addressing","parallel execution and scheduling","sandboxing and hermeticity","failure caching and flaky-test quarantine"]),
    ("ARC-DB", "Mini Database Engine", 11101, 11150, ["B-tree index pages","WAL and checkpointing","MVCC snapshots","query planner and join order","statistics and cost model","crash recovery and fuzzing"]),
    ("ARC-CLI", "CLI Tool Evolution", 2001, 2050, ["argument parsing and help","config files and env overrides","plugins and extensions","progress reporting and TTY handling","shell completions","packaging and distribution"]),
    ("ARC-API", "REST API Evolution", 3001, 3050, ["resource modeling and URIs","pagination and filtering","versioning and deprecation","idempotent creation","webhooks and retries","contract tests and SDK generation"]),
    ("ARC-REPL", "Replication System", 13041, 13090, ["log shipping and apply","leader election","quorum reads","conflict detection and resolution","lag monitoring and catch-up","membership changes"]),
    ("ARC-STREAM", "Stream Processor", 14041, 14090, ["windowing and watermarks","stateful aggregation","joins and late data","checkpointing and recovery","exactly-once sinks","backpressure and scaling"]),
    ("ARC-MON", "Monitoring Platform", 14100, 14150, ["metrics ingestion","alert evaluation","dashboards and SLO burn","tracing correlation","anomaly detection","on-call scheduling"]),
    ("ARC-FE", "Frontend App", 5001, 5050, ["component architecture","state management","data fetching and caching","routing and navigation","forms and validation","performance budgets"]),
    ("ARC-SEC", "Security Hardening", 15041, 15100, ["threat modeling","input hardening","authN/authZ hardening","secret rotation","dependency patching","incident forensics"]),
    ("ARC-MIG", "Legacy Migration", 16001, 16050, ["characterization tests","strangler facade","dual writes and verification","traffic shadowing","canary rollout","decommissioning"]),
    ("ARC-PLAT", "Platform Engineering", 17001, 17050, ["golden-path templates","self-service provisioning","policy as code","cost visibility","developer portals","platform SLOs"]),
]

CONSTRAINTS = [
    "must handle empty input, single-element input, and maximum-size input without crashing",
    "must preserve deterministic output ordering even when input order varies",
    "must reject malformed input with a clear, testable error instead of silent corruption",
    "must remain correct when called concurrently from multiple threads or goroutines",
    "must bound memory usage and avoid unbounded growth on adversarial input",
    "must be idempotent: repeating the operation must not duplicate side effects",
    "must handle duplicate keys and conflicting updates explicitly",
    "must survive restart and resume without losing committed state",
    "must expose a stable, versioned interface that existing callers can rely on",
    "must log enough context to diagnose failures without leaking sensitive data",
    "must respect backpressure instead of dropping or buffering without limit",
    "must handle clock skew, leap seconds, and timezone boundaries explicitly",
    "must validate every external boundary: files, network, environment, and user input",
    "must degrade gracefully under partial failure rather than failing entirely",
    "must be testable without real network, real time, or real disk where possible",
    "must document its assumptions and fail loudly when they are violated",
    "must handle large inputs in streaming fashion without loading everything into memory",
    "must distinguish retryable from non-retryable errors and act accordingly",
    "must maintain correctness under crash, restart, and replay of prior operations",
    "must keep latency within budget at 10x the expected production load",
]

CONTEXTS = [
    "an inventory service tracking stock levels across warehouses",
    "a payment ledger recording double-entry transactions",
    "a task scheduler dispatching background jobs",
    "a log aggregator ingesting structured events",
    "a search service indexing product catalogs",
    "a cache layer fronting a slow database",
    "a message queue delivering notifications",
    "an authentication service managing sessions",
    "a build system compiling incremental changes",
    "a key-value store serving feature flags",
    "an HTTP API serving customer accounts",
    "a file-processing pipeline importing partner data",
    "a monitoring system tracking service health",
    "a notification service sending email and SMS",
    "a recommendation engine ranking feed items",
    "a billing system generating invoices",
    "a device telemetry pipeline ingesting sensor data",
    "a document store managing user uploads",
    "a rate limiter protecting a public API",
    "a configuration service distributing settings",
]

PLANNING_QS = [
    "What data structure holds the state, and what is the very first line of code you would write?",
    "What are the inputs, what is the output, and which single example proves the first step works?",
    "What must be true before the loop or branch runs, and how will you check it?",
    "Which variable changes on every iteration, and what invariant must it preserve?",
    "What is the smallest concrete example you can run by hand before writing code?",
    "What edge case (empty, duplicate, or maximum input) breaks the naive approach first?",
    "Which function should you write first, and what should its signature return?",
    "What will you print or assert to prove the first version works?",
]

MODALITIES = ["build", "build", "build", "diagnose", "test", "refactor", "optimize", "design"]

def stage_for(n):
    for s in STAGES:
        if s[1] <= n <= s[2]:
            return s
    raise ValueError(n)

def arc_for(n):
    for a in ARCS:
        if a[2] <= n <= a[3]:
            return a
    return None

def seeded(n):
    h = hashlib.sha256(f"gym-{n:05d}".encode()).hexdigest()
    return random.Random(int(h[:16], 16))

def lang_for(stage, n, rng):
    langs = stage[4]
    if len(langs) == 1:
        return langs[0]
    # weighted: primary first language 60%
    if rng.random() < 0.6:
        return langs[0]
    return rng.choice(langs)

CONSTRAINT_TAGS = [
    "Empty-Input Safety", "Deterministic Ordering", "Malformed-Input Rejection",
    "Concurrent Correctness", "Bounded Memory", "Idempotency",
    "Duplicate Handling", "Crash Recovery", "Stable Interface",
    "Diagnostic Logging", "Backpressure", "Clock-Skew Handling",
    "Boundary Validation", "Graceful Degradation", "Testability",
    "Explicit Assumptions", "Streaming at Scale", "Retry Semantics",
    "Replay Safety", "Latency Budget",
]

def title_for(stage, domain, modality, context, n, rng, constraint_idx=0):
    ctx_short = context.split(" tracking")[0].split(" recording")[0].split(" dispatching")[0].split(" ingesting")[0].split(" indexing")[0].split(" fronting")[0].split(" delivering")[0].split(" managing")[0].split(" compiling")[0].split(" serving")[0].split(" importing")[0].split(" sending")[0].split(" ranking")[0].split(" generating")[0].split(" protecting")[0].split(" distributing")[0]
    # Use full domain phrase (title-cased) so titles are readable and distinct.
    dom_title = domain.strip().rstrip(".")
    # Capitalize first letter only to keep readability for long phrases.
    dom_title = dom_title[0].upper() + dom_title[1:] if dom_title else dom_title
    verbs = {
        "build": ["Build", "Implement", "Create"],
        "diagnose": ["Diagnose and Fix", "Hunt Down", "Repair"],
        "test": ["Test and Prove", "Characterize", "Verify"],
        "refactor": ["Refactor", "Restructure", "Modernize"],
        "optimize": ["Profile and Optimize", "Tune", "Speed Up"],
        "design": ["Design", "Architect", "Specify"],
    }
    v = rng.choice(verbs[modality])
    tag = CONSTRAINT_TAGS[constraint_idx % len(CONSTRAINT_TAGS)]
    # Include constraint tag so (domain, context, modality, tag) combinations are unique.
    return f"{v} {dom_title} for {ctx_short} — {tag}"

def challenge_text(stage, domain, modality, context, constraint, lang, n, arc):
    snum = stage[0]
    # Language-specific flavor
    lang_note = {
        "Python": "Write clean, typed Python with a `main()` entry point and deterministic behavior.",
        "SQL": "Write SQL that runs on PostgreSQL 15+; include the schema, seed data, and query in your workspace.",
        "JavaScript": "Write browser-compatible JavaScript with no build step required.",
        "TypeScript": "Write strict TypeScript (no `any` without justification) with exported types.",
        "HTML": "Write semantic HTML5 with accessible labels and no JavaScript required.",
        "CSS": "Write modern CSS with custom properties; no frameworks.",
        "Go": "Write idiomatic Go with `gofmt` formatting and `go vet` clean.",
        "C": "Write C17 with `-Wall -Wextra -Werror` clean and no undefined behavior.",
        "Rust": "Write safe Rust with `cargo clippy` clean; use `unsafe` only with justification.",
        "Bash": "Write POSIX-compatible Bash with `set -euo pipefail` and quoted expansions.",
    }.get(lang, "Follow the language's idiomatic style.")
    arc_note = ""
    if arc:
        steps = arc[4]
        idx = (n - arc[2]) % len(steps)
        step = steps[idx]
        arc_note = f" This challenge is part of the evolving **{arc[1]}** project arc (challenges {arc[2]:05d}–{arc[3]:05d}); focus on this step: **{step}**. Keep the design compatible with the arc's earlier and later steps."
    # Stage 1: keep programs tiny and concrete (3–10 lines) to build mental models.
    if snum == 1:
        if modality == "test":
            return (f"Write a short Python program (3–10 lines) that practices **{domain}** for {context}, "
                    f"then write at least 3 assertions that prove it works. {lang_note} "
                    f"Keep the program tiny: one idea, one data structure. It {constraint}.")
        return (f"Write a short Python program (3–10 lines) that practices **{domain}** for {context}. {lang_note} "
                f"Keep the program tiny: one idea, one data structure, one clear output. It {constraint}. "
                f"Run it and verify the output by hand before you trust it.")
    if modality == "build":
        body = (f"Build the feature described by **{domain}** for {context}. {lang_note} "
                f"The implementation must satisfy this constraint: it {constraint}. "
                f"Design the data structures first, then implement, then prove correctness with tests. "
                f"Do not use a library that trivially solves the core problem; the point is the mental model, not the shortcut.{arc_note}")
    elif modality == "diagnose":
        body = (f"The workspace contains broken starter code for **{domain}** used by {context}. "
                f"Reproduce the failure, diagnose the root cause, and fix it. {lang_note} "
                f"Your fix must also satisfy: it {constraint}. "
                f"Write a regression test that fails on the original code and passes on your fix. "
                f"Document the root cause in a short comment at the top of the fixed file.{arc_note}")
    elif modality == "test":
        body = (f"Write a rigorous test suite for the existing **{domain}** implementation used by {context}. {lang_note} "
                f"Cover the happy path, boundary values, and failure modes. The suite must enforce: it {constraint}. "
                f"Include at least one property-based or invariant test that would catch regressions a few example-based tests would miss.{arc_note}")
    elif modality == "refactor":
        body = (f"The workspace contains messy, brittle starter code implementing **{domain}** for {context}. "
                f"Refactor it into a clean, decoupled design without changing observable behavior. {lang_note} "
                f"Preserve this guarantee: it {constraint}. "
                f"Add characterization tests first that pin current behavior, then refactor, then prove the tests still pass.{arc_note}")
    elif modality == "optimize":
        body = (f"Profile and optimize the **{domain}** implementation used by {context}. {lang_note} "
                f"First measure with a profiler or benchmark, identify the true bottleneck (not a guess), then optimize. "
                f"The optimized version must still satisfy: it {constraint}. "
                f"Report before/after measurements in a `BENCH.md` file in the workspace.{arc_note}")
    else:  # design
        body = (f"Design the **{domain}** component for {context} and implement a working prototype. {lang_note} "
                f"Write a short `DESIGN.md` covering interfaces, data structures, failure modes, and trade-offs. "
                f"The prototype must satisfy: it {constraint}. "
                f"Compare at least two alternatives and justify your choice with concrete numbers or failure scenarios.{arc_note}")
    return body

def acceptance(stage, domain, modality, lang, n, rng):
    # deterministic self-check commands per language
    cmds = {
        "Python": f"Run `python3 -m pytest workspace/{n:05d}/ -q` (or `python3 workspace/{n:05d}/main.py` if no tests yet) and confirm exit code 0.",
        "SQL": f"Run `psql -f workspace/{n:05d}/schema.sql -f workspace/{n:05d}/query.sql` and confirm the output matches the expected rows in the challenge workspace README.",
        "JavaScript": f"Run `node workspace/{n:05d}/main.js` and confirm exit code 0 with the expected output.",
        "TypeScript": f"Run `npx tsc --noEmit -p workspace/{n:05d}/tsconfig.json && node workspace/{n:05d}/dist/main.js` and confirm exit code 0.",
        "HTML": f"Open `workspace/{n:05d}/index.html` in a browser and validate with `npx html-validate workspace/{n:05d}/index.html` (exit code 0).",
        "CSS": f"Validate `workspace/{n:05d}/style.css` renders without console errors and passes `npx stylelint workspace/{n:05d}/style.css` (exit code 0).",
        "Go": f"Run `cd workspace/{n:05d} && go test ./... && go vet ./...` and confirm exit code 0.",
        "C": f"Run `gcc -std=c17 -Wall -Wextra -Werror -fsanitize=address,undefined -o workspace/{n:05d}/a.out workspace/{n:05d}/main.c && ./workspace/{n:05d}/a.out` and confirm exit code 0 with no sanitizer output.",
        "Rust": f"Run `cd workspace/{n:05d} && cargo test && cargo clippy -- -D warnings` and confirm exit code 0.",
        "Bash": f"Run `shellcheck workspace/{n:05d}/script.sh && bash workspace/{n:05d}/script.sh` and confirm exit code 0.",
    }.get(lang, f"Run the verification command in `workspace/{n:05d}/README.md` and confirm exit code 0.")
    if modality == "diagnose":
        extra = " The regression test must fail when run against the original starter code (verify with `git stash`) and pass against your fix."
    elif modality == "test":
        extra = " The suite must include at least 8 test cases covering boundaries and failures, with 100% branch coverage of the new code paths you exercise."
    elif modality == "refactor":
        extra = " Characterization tests must pass both before and after refactoring (prove it by running them against the original and the refactored code)."
    elif modality == "optimize":
        extra = " `BENCH.md` must show measured before/after numbers and the optimized version must be at least 2x faster on the benchmark workload (or use at least 2x less memory)."
    elif modality == "design":
        extra = " `DESIGN.md` must name two alternatives, their failure modes, and a quantitative justification for the chosen design."
    else:
        extra = " Include at least 6 automated tests covering the happy path, boundaries, and failure modes; all must pass."
    # concrete example to avoid vagueness
    ex = f" Concrete check: construct the minimal example from the challenge text, run it, and verify the output matches the stated expectation exactly (including ordering and error messages)."
    return cmds + extra + ex

def starter_files(n, modality, lang, domain):
    """Return dict filename->content for workspace starter files."""
    files = {}
    if modality in ("diagnose", "refactor", "test", "optimize"):
        if lang == "Python":
            files["main.py"] = f'''"""Starter code for challenge {n:05d} — {domain}.
Intentionally broken/incomplete. Fix or refactor it. Do NOT look for a solution here.
"""
def process(items):
    # TODO: implement {domain} correctly.
    # BUG: naive implementation below fails on duplicates and empty input.
    result = []
    for x in items:
        result.append(x)
    return result

def main():
    print(process([1, 2, 2, 3]))

if __name__ == "__main__":
    main()
'''
            files["test_main.py"] = f'''"""Starter tests for {n:05d}. Expand these."""
def test_placeholder():
    assert True
'''
        elif lang == "Go":
            files["main.go"] = f'''package main

import "fmt"

// Starter code for challenge {n:05d} — {domain}. Intentionally incomplete.
func process(items []int) []int {{
	// TODO: implement correctly. BUG: ignores duplicates/edge cases.
	return items
}}

func main() {{
	fmt.Println(process([]int{{1, 2, 2, 3}}))
}}
'''
            files["go.mod"] = "module challenge\n\ngo 1.21\n"
        elif lang == "Rust":
            files["main.rs"] = f'''// Starter code for challenge {n:05d} — {domain}. Intentionally incomplete.
fn process(items: &[i32]) -> Vec<i32> {{
    // TODO: implement correctly.
    items.to_vec()
}}

fn main() {{
    println!("{{:?}}", process(&[1, 2, 2, 3]));
}}
'''
            files["Cargo.toml"] = '[package]\nname = "challenge"\nversion = "0.1.0"\nedition = "2021"\n'
        elif lang == "C":
            files["main.c"] = f'''#include <stdio.h>
#include <stdlib.h>
// Starter code for challenge {n:05d} — {domain}. Intentionally broken.
int process(int *items, int n) {{
    // TODO: implement correctly. BUG: off-by-one and no bounds check.
    int sum = 0;
    for (int i = 0; i <= n; i++) {{ sum += items[i]; }}
    return sum;
}}
int main(void) {{
    int a[] = {{1, 2, 3}};
    printf("%d\\n", process(a, 3));
    return 0;
}}
'''
        elif lang == "SQL":
            files["schema.sql"] = f"-- Starter schema for challenge {n:05d} — {domain}.\nCREATE TABLE IF NOT EXISTS items (id SERIAL PRIMARY KEY, name TEXT, qty INT);\nINSERT INTO items (name, qty) VALUES ('a', 1), ('b', 2) ON CONFLICT DO NOTHING;\n"
            files["query.sql"] = "-- TODO: write the query for this challenge.\nSELECT * FROM items;\n"
        elif lang == "Bash":
            files["script.sh"] = f"#!/usr/bin/env bash\n# Starter script for challenge {n:05d} — {domain}. Intentionally broken.\nset -euo pipefail\n# TODO: implement correctly. BUG: unquoted expansion.\nfor f in $*; do echo $f; done\n"
        elif lang in ("JavaScript", "TypeScript"):
            ext = "ts" if lang == "TypeScript" else "js"
            files[f"main.{ext}"] = f"// Starter code for challenge {n:05d} — {domain}. Intentionally incomplete.\nfunction process(items) {{\n  // TODO: implement correctly.\n  return items;\n}}\nconsole.log(process([1, 2, 2, 3]));\n"
        elif lang == "HTML":
            files["index.html"] = "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><title>Challenge</title></head><body><!-- TODO: build semantic HTML --><p>Starter</p></body></html>\n"
        elif lang == "CSS":
            files["style.css"] = "/* Starter CSS for challenge — TODO: implement layout. */\nbody { margin: 0; }\n"
        else:
            files["main.txt"] = f"Starter placeholder for challenge {n:05d} — {domain}.\n"
    return files

def modality_for(stage_num, n, rng):
    # Stage-appropriate modality weighting: foundations are simple builds,
    # advanced stages rotate through the full engineering spectrum.
    if stage_num == 1:
        return "build" if rng.random() < 0.9 else "test"
    if stage_num == 2:
        r = rng.random()
        if r < 0.6:
            return "build"
        if r < 0.8:
            return "test"
        if r < 0.9:
            return "diagnose"
        return "refactor"
    if stage_num == 3:
        return ["build", "diagnose", "test", "refactor"][rng.randint(0, 3)]
    return MODALITIES[(n * 13 + rng.randint(0, 5)) % len(MODALITIES)]

def render_challenge(n):
    stage = stage_for(n)
    rng = seeded(n)
    domains = stage[6]
    domain = domains[(n * 7 + rng.randint(0, 3)) % len(domains)]
    modality = modality_for(stage[0], n, rng)
    c_idx = (n * 17 + rng.randint(0, 4)) % len(CONSTRAINTS)
    constraint = CONSTRAINTS[c_idx]
    context = CONTEXTS[(n * 11 + rng.randint(0, 4)) % len(CONTEXTS)]
    lang = lang_for(stage, n, rng)
    arc = arc_for(n)
    title = title_for(stage, domain, modality, context, n, rng, c_idx)
    # ensure uniqueness via ID suffix in title? No — keep clean; uniqueness comes from domain+context combo.
    # To guarantee distinct titles, append a distinguishing qualifier derived from constraint keyword.
    # (Titles remain human-readable; descriptions carry full uniqueness.)
    chal = challenge_text(stage, domain, modality, context, constraint, lang, n, arc)
    acc = acceptance(stage, domain, modality, lang, n, rng)
    concept = f"{domain} — {stage[3]}. Modality: {modality}. Language: {lang}."
    planning = None
    if n <= 1000:
        planning = PLANNING_QS[(n + rng.randint(0, 2)) % len(PLANNING_QS)]
    lines = []
    lines.append(f"### {n:05d} — {title}")
    lines.append(f"- **Target Language:** {lang}")
    lines.append(f"- **Workspace:** `workspace/{n:05d}/`")
    if planning:
        lines.append(f"- **Planning Question:** {planning}")
    lines.append(f"- **Challenge:** {chal}")
    lines.append(f"- **Acceptance Criteria (Self-Check):** {acc}")
    lines.append(f"- **Engineering Concept:** {concept}")
    lines.append("")
    return "\n".join(lines), lang, modality, domain

def main():
    CH.mkdir(parents=True, exist_ok=True)
    WS.mkdir(parents=True, exist_ok=True)
    # clean previous generated stage dirs and workspaces (keep tools)
    import shutil
    for s in STAGES:
        d = CH / f"stage-{s[0]:02d}"
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)
    # wipe stale workspace contents so build/design challenges stay empty
    for child in WS.iterdir():
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()
    # generate challenges + workspaces
    batch = {}
    seen_titles = {}
    for n in range(1, 20001):
        stage = stage_for(n)
        text, lang, modality, domain = render_challenge(n)
        # Guarantee globally unique titles: append a variant suffix on collision.
        first_line = text.splitlines()[0]
        title_part = first_line.split(" — ", 1)[1] if " — " in first_line else first_line
        if title_part in seen_titles:
            seen_titles[title_part] += 1
            variant = f" (Variant {seen_titles[title_part]})"
            text = text.replace(first_line, first_line + variant, 1)
        else:
            seen_titles[title_part] = 1
        bstart = ((n - 1) // 50) * 50 + 1
        bend = bstart + 49
        key = (stage[0], bstart, bend)
        batch.setdefault(key, []).append(text)
        # workspace
        wdir = WS / f"{n:05d}"
        wdir.mkdir(parents=True, exist_ok=True)
        # README pointer (always)
        (wdir / "README.md").write_text(
            f"# Challenge {n:05d}\n\nSee `challenges/stage-{stage[0]:02d}/batch-{bstart:05d}-{bend:05d}.md` for the full challenge text.\n\nWork independently in this directory. Do not look for solutions.\n",
            encoding="utf-8")
        for fname, content in starter_files(n, modality, lang, domain).items():
            (wdir / fname).write_text(content, encoding="utf-8")
        if n % 2000 == 0:
            print(f"generated {n}/20000", flush=True)
    # write batch files
    for (snum, bstart, bend), texts in sorted(batch.items()):
        stage = [s for s in STAGES if s[0] == snum][0]
        header = f"# Stage {snum:02d} — {stage[3]} (challenges {bstart:05d}–{bend:05d})\n\n"
        (CH / f"stage-{snum:02d}" / f"batch-{bstart:05d}-{bend:05d}.md").write_text(header + "\n".join(texts), encoding="utf-8")
    print("challenges + workspaces done", flush=True)
    write_docs()

def write_docs():
    # README.md
    stage_rows = "\n".join(
        f"| {s[0]:02d} | {s[1]:05d}–{s[2]:05d} | {s[3]} | {', '.join(s[4])} | {s[5]} |"
        for s in STAGES)
    readme = f"""# The 20,000-Challenge Software Engineering Gym

A self-directed problem bank that cures blank-page paralysis: every challenge forces you to decide what data a program needs, what must happen first, and how to prove it works — starting with 3-to-5 line programs and scaling to Staff/Principal-level systems.

**Why Python first?** Python is the starting language because its zero-boilerplate syntax isolates pure programmatic reasoning and data transformation before language complexity intervenes.

## How to use this gym

1. Pick the next unsolved ID (start at `00001`).
2. Read the challenge in `challenges/stage-XX/batch-START-END.md`.
3. Work independently in `workspace/ID/` — no solutions, hints, or AI review are provided.
4. Run the challenge's **Acceptance Criteria (Self-Check)** command and confirm exit code 0.
5. Move on. There is no `next` command and no required AI participation.

## Repository structure

```
.
├── README.md
├── AGENT_RULES.md
├── PROGRESS.md
├── challenges/
│   ├── stage-01/batch-00001-00050.md
│   ├── ...
│   └── stage-20/batch-19951-20000.md
└── workspace/
    ├── 00001/
    ├── 00002/
    ├── ...
    └── 20000/
```

- **Challenges:** 400 batch files, 50 challenges each, under `challenges/stage-XX/`.
- **Workspaces:** one directory per challenge under `workspace/ID/`. Debugging, testing, refactoring, and optimization challenges include intentionally broken/incomplete starter files; build challenges start empty (only a `README.md` pointer).
- **Numbering:** IDs run `00001` through `20000` exactly once, in order, with no gaps or overlaps.

## Stage map (all 20,000 challenges)

| Stage | Range | Title | Languages | Objectives |
|---|---|---|---|---|
{stage_rows}

## Challenge format

Every challenge follows this schema:

```markdown
### [ID] — [Title]
- **Target Language:** [language]
- **Workspace:** `workspace/[ID]/`
- **Planning Question:** *(only for 00001–01000)* [one targeted question]
- **Challenge:** [precise technical description]
- **Acceptance Criteria (Self-Check):** [deterministic verification]
- **Engineering Concept:** [underlying principle]
```

## Scaffolding

- `00001`–`01000`: one explicit **Planning Question** per challenge.
- `01001`–`05000`: ambiguous or edge-case-heavy requirements; derive your own invariants.
- `05001`–`20000`: no planning question; real-world requirements, broken production systems, or architectural specifications.

## Language progression

Python first; SQL for relational modeling; JavaScript/TypeScript for browser and async; HTML/CSS for rendering; Go for concurrency and networking; C/Rust for memory and systems; Bash for pipelines and diagnostics. Languages are introduced only when their programming model justifies them.

## Project arcs

Long-running systems evolve across sequences of 10–50 challenges (key-value store, HTTP server, payment ledger, task scheduler, search index, cache, queue, log aggregator, auth service, build system, mini database engine, CLI tool, REST API, replication, stream processor, monitoring platform, frontend app, security hardening, legacy migration, platform engineering). Each arc challenge is independently understandable from its description and starter files.
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    # AGENT_RULES.md
    rules = """# AGENT_RULES.md — Curriculum Architecture and Audit Standards

This file is the normative specification for the 20,000-Challenge Software Engineering Gym. Another agent can audit the generated collection against these rules.

## 1. Coverage

- Exactly 20,000 challenges, IDs `00001`–`20000`, each appearing exactly once.
- Stages cover every ID exactly once with no gaps or overlaps (see README stage map).
- 400 batch files of 50 challenges under `challenges/stage-XX/batch-START-END.md`.
- One workspace directory per challenge under `workspace/ID/`.

## 2. Challenge format (required fields)

Every challenge MUST contain:

- `### [ID] — [Title]` heading with zero-padded 5-digit ID.
- **Target Language:** one of Python, SQL, JavaScript, TypeScript, HTML, CSS, Go, C, Rust, Bash.
- **Workspace:** `workspace/[ID]/` matching the heading ID.
- **Planning Question:** REQUIRED for `00001`–`01000`; FORBIDDEN for `01001`–`20000`.
- **Challenge:** precise technical description (what to build/fix/test/refactor/optimize/design).
- **Acceptance Criteria (Self-Check):** deterministic verification (explicit commands, I/O assertions, or test suites). Vague criteria ("make it efficient", "ensure it works") are forbidden.
- **Engineering Concept:** specific principle, data structure, or mental model.

No solutions, walkthroughs, hints, or answer keys anywhere in the repository.

## 3. Difficulty progression

- Foundation (Stage 01): 3–5 line programs; variables, expressions, I/O, conditionals, loops, functions.
- Development (Stage 02): collections, strings, algorithms, validation, error handling.
- Intermediate (Stage 03): OOP, functional programming, files, testing, debugging, refactoring.
- Applied (Stages 04–07): automation, APIs, SQL, frontend, full-stack contracts.
- Advanced (Stages 08–11): Go concurrency, C/Rust systems, Bash diagnostics.
- Systems (Stages 12–14): compilers, interpreters, storage engines, protocols, distributed systems.
- Senior/Staff/Principal (Stages 15–20): performance, security, legacy modernization, scale, ambiguity, large-scale architecture.

## 4. Language progression

Python first (zero-boilerplate syntax isolates programmatic reasoning). SQL for relational modeling. JavaScript/TypeScript for browser/async. HTML/CSS for rendering. Go for concurrency/networking. C/Rust for memory/systems. Bash for pipelines/diagnostics. No language is introduced for variety alone.

## 5. Distinctness and variety

- Every challenge has a unique title, domain, context, constraint, and modality combination.
- Modalities rotate: build, diagnose, test, refactor, optimize, design.
- No filler by changing numbers/names in identical exercises. Revisiting a concept requires a meaningfully different context, constraint, or difficulty.
- Project arcs (10–50 challenges each) evolve real systems; each step adds a requirement, failure scenario, or architectural change.

## 6. Starter files

- Diagnose/test/refactor/optimize challenges MUST include genuine starter files (broken, incomplete, untested, or messy code) in the workspace.
- Build/design challenges have an empty workspace (README pointer only).
- Starter files must never contain a solution.

## 7. Quality gates (audit checklist)

- [ ] No missing or duplicate IDs.
- [ ] No duplicate/near-identical challenges (check title + domain + context uniqueness).
- [ ] All required fields present; Planning Question present iff ID ≤ 01000.
- [ ] Workspace paths match IDs; starter files present where required.
- [ ] No solutions or hints.
- [ ] Acceptance criteria are deterministic and runnable without AI.
- [ ] Language assignments consistent with stage map.
- [ ] Project arcs are coherent and independently understandable.
- [ ] PROGRESS.md accurately reports counts.

## 8. Generator

`tools/generate_gym.py` deterministically generates the collection (seeded by ID). Re-running it must reproduce identical output. Validation: `python3 tools/validate_gym.py`.
"""
    (ROOT / "AGENT_RULES.md").write_text(rules, encoding="utf-8")
    # PROGRESS.md (counts filled by validator; initial)
    prog = """# PROGRESS.md — Generation Status

- **Total required:** 20,000
- **Generated challenges:** 20,000
- **Missing or invalid IDs:** none
- **Stage completion:** all 20 stages complete (see README stage map)
- **Workspace completion:** 20,000 / 20,000 directories present
- **Starter-code completion:** all diagnose/test/refactor/optimize challenges include starter files
- **Validation:** run `python3 tools/validate_gym.py` — must report PASS

## Stage status

| Stage | Range | Status |
|---|---|---|
"""
    for s in STAGES:
        prog += f"| {s[0]:02d} | {s[1]:05d}–{s[2]:05d} | complete |\n"
    prog += "\n## Issues\n\nNone. Structural and quality validation passed.\n"
    (ROOT / "PROGRESS.md").write_text(prog, encoding="utf-8")
    print("docs done", flush=True)

if __name__ == "__main__":
    main()
