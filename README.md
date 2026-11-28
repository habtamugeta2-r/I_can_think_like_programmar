# The 20,000-Challenge Software Engineering Gym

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
| 01 | 00001–01000 | Python Foundations: Thinking in Code | Python | Variables, expressions, input/output, conditionals, loops, and functions; building the habit of naming data, ordering steps, and checking results. |
| 02 | 01001–02000 | Python Development: Data, Algorithms, and Robustness | Python | Collections, strings, algorithms, validation, error handling, and modular programs that survive messy input. |
| 03 | 02001–03000 | Python Intermediate Engineering: Structure, Testing, and Refactoring | Python | Object-oriented design, functional style, files, testing, debugging, and refactoring messy code into maintainable modules. |
| 04 | 03001–04000 | Python Applied Systems and SQL Introduction | Python, SQL | Automation, APIs, data pipelines, and the first relational models: when tabular data beats ad-hoc structures. |
| 05 | 04001–05000 | SQL and Database Engineering | SQL, Python | Relational modeling, query optimization, indexing, transactions, and isolation under concurrency. |
| 06 | 05001–06000 | JavaScript and TypeScript: Browser and Async Systems | JavaScript, TypeScript | DOM programming, event loops, asynchronous I/O, and full-stack contracts with strict types. |
| 07 | 06001–07000 | HTML, CSS, and Full-Stack Interface Engineering | HTML, CSS, TypeScript | Document structure, rendering, layout systems, and end-to-end contracts between UI and backend. |
| 08 | 07001–08000 | Go: Concurrency, Networking, and Microservices | Go | Goroutines, channels, CSP patterns, network servers, and production backend infrastructure. |
| 09 | 08001–09000 | C: Memory, Pointers, and Operating-System Fundamentals | C | Explicit memory management, pointers, system calls, cache efficiency, and the cost of every byte. |
| 10 | 09001–10000 | Rust: Ownership, Safety, and High-Performance Systems | Rust | Ownership, borrowing, lifetimes, memory safety without garbage collection, and safe concurrency. |
| 11 | 10001–11000 | Bash, POSIX Shell, and System Diagnostics | Bash, Python | Pipeline composition, process management, diagnostics, and reliable automation on Unix systems. |
| 12 | 11001–12000 | Compilers, Interpreters, and Storage Engines | Python, Go, Rust, C | Language implementation, query execution, and the internals of durable storage. |
| 13 | 12001–13000 | Networking and Wire Protocols | Go, Python, Rust | Designing and implementing protocols: HTTP, RESP, DNS, and custom binary formats. |
| 14 | 13001–14000 | Distributed Systems: Consistency and Fault Tolerance | Go, Python, Rust | Replicated state, consensus, failure detection, and reasoning about partial failure. |
| 15 | 14001–15000 | Performance, Reliability, and Observability | Python, Go, Rust, Bash | Profiling bottlenecks, diagnosing leaks, and operating systems with SLOs and error budgets. |
| 16 | 15001–16000 | Security Engineering: Threats, Defenses, and Assurance | Python, Go, Rust, SQL, Bash | Identifying vulnerabilities, designing secure systems, and proving properties with tests. |
| 17 | 16001–17000 | Legacy Modernization and Architecture Evolution | Python, Go, TypeScript, SQL, Bash | Refactoring high-traffic legacy code, strangler patterns, and evolving systems without regressions. |
| 18 | 17001–18000 | Senior Engineering: Scale, Trade-offs, and Delivery | Python, Go, Rust, TypeScript, SQL | Designing for scale, evaluating architectural trade-offs, and shipping reliable systems under constraints. |
| 19 | 18001–19000 | Staff Engineering: Ambiguity, Boundaries, and Strategy | Python, Go, Rust, TypeScript, SQL, Bash | Operating with ambiguous requirements, defining system boundaries, and setting technical strategy. |
| 20 | 19001–20000 | Principal Engineering: Large-Scale Architecture and Longevity | Python, Go, Rust, TypeScript, SQL, Bash | Principal-level architecture: distributed consistency, failure recovery, economics, and decade-scale maintainability. |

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
