# AGENT_RULES.md — Curriculum Architecture and Audit Standards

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
