# Progression

The collection is one sequence, not a set of courses. This document explains how difficulty is constructed, what each band demands, and how to tell when you are ready to move on. It is deliberately not a topic syllabus: concepts appear when a problem needs them, in whatever order the problem requires.

## The five bands

| Band | IDs | Problems | What changes |
| --- | --- | --- | --- |
| Beginner | 00001-03000 | 3,000 | One artifact, one process, explicit rules, small data, hand-checkable results |
| Easy | 03001-07000 | 4,000 | Several rules interacting, reruns and corrections, partial failure, validation and reporting |
| Intermediate | 07001-11500 | 4,500 | Multiple components, concurrency or shared state, resource budgets, compatibility |
| Advanced | 11501-16500 | 5,000 | Multiple processes or services, partitions, migrations, auditability, adversarial input |
| Expert | 16501-20000 | 3,500 | Failure as normal, consistency under partition, regulatory evidence, security boundaries, cost ceilings |

Difficulty does not rise because the problem text gets longer. Mean problem length is roughly flat from Intermediate onward. It rises because the number of interacting obligations, the severity of failure, and the amount of judgment required all increase.

## The dimensions of difficulty

Every problem is placed by its demands along several dimensions, not by its subject label.

1. **Scope of change.** A single function or file, then a module, then a package with tests, then a system with components, then a system that must survive upgrades and failures.
2. **State.** No persistent state, then files, then concurrent readers and writers, then replicas that disagree, then history that must remain auditable.
3. **Failure.** Nothing fails, then invalid input, then partial failure and interruption, then dependency failure, then partition and crash at arbitrary points.
4. **Scale.** Dozens of records, then thousands, then tens of thousands in continuous operation, then millions across services, then production volume with bursty load.
5. **Constraints.** Correctness alone, then memory and time budgets, then compatibility and migration windows, then hard cost and latency ceilings, then regulatory and privacy obligations.
6. **Unknowns.** Fully specified, then under-specified requirements that must be made measurable, then conflicting stakeholder needs and architecture decisions with no single right answer.
7. **Evidence.** A hand-checked example, then a test suite, then benchmarks and profiles, then fault injection and replay, then audit trails and reproducible verification.

A Beginner problem might use only dimensions 1-2 at their lowest settings. An Expert problem typically combines five or six dimensions, and the hard part is usually the interaction between them rather than any single requirement.

## How the sequence is built

The bank interleaves all 40 subject areas in every band. Within a band, problems are ordered by a complexity score derived from the archetype's intrinsic difficulty, the engineering pressure in play, the behavioural variant and the number of obligations. The result is a gradual climb inside each band while subject matter keeps changing.

This has two consequences:

- You cannot skip a band by switching topics; every topic is present everywhere.
- You will repeatedly meet a familiar kind of problem under new constraints. That is the point. The second cache problem is not the first one with a different noun; it has a different contract, different failure behavior and different evidence requirements.

Early in a band you will mostly be asked to make something correct. Later in the same band you will be asked to make it correct while it is incomplete, concurrent, migrating, audited or under attack.

## What each band expects of you

### Beginner (00001-03000)

You should be able to: turn a written rule into working code; handle empty, single and boundary inputs; produce deterministic output; write a few tests; and explain your assumptions. Problems use small data and one process. A wrong answer is recoverable, but it is still wrong.

Do not treat these as warm-ups to rush. The habits that matter later - explicit contracts, exact arithmetic, reproducible output, honest rejection - are formed here.

### Easy (03001-07000)

The rules now interact. Inputs arrive in batches and must be rerunnable. Some problems involve partial failure, duplicate delivery, or two sources that disagree. You must produce reports that someone else can act on, and you must preserve behavior while changing structure.

A solution that works once is not enough; it must work on the second run, after a correction, and when one record is malformed.

### Intermediate (07001-11500)

Components interact, state is shared, and resources are bounded. You will meet concurrency and lost updates, caching and invalidation, checkpointing, query behavior, versioned formats and performance targets. You are expected to measure rather than guess, and to make failure visible.

At this level, "it passes the tests" is a starting point. The acceptance criteria ask for behavior under load, after interruption, and at the stated scale.

### Advanced (11501-16500)

The network is unreliable, upgrades happen while traffic continues, and history must remain readable. Problems require multi-process designs, migration plans with rollback, threat models, audit trails, and explicit consistency guarantees. You must choose between defensible alternatives and state what you gave up.

You will often be unable to satisfy every requirement fully; the task is to make the trade-off explicit, quantify it, and protect the property that matters most.

### Expert (16501-20000)

Failure is the normal case. Nodes restart, messages duplicate, clocks disagree, attackers submit crafted input, and auditors ask for evidence months later. Problems combine security, consistency, operability, cost and compatibility. Several have no single correct architecture; they have architectures whose failure modes you must know.

Expert work is judged by what happens when the assumption breaks, not by the elegance of the happy path.

## How to know you are done

A problem is finished when:

1. Every acceptance criterion can be demonstrated, not asserted.
2. The important cases are handled explicitly, with tests or recorded evidence.
3. You can explain the design and its main trade-off in a short written note.
4. A reviewer can run your work from a clean checkout using only the documented commands.
5. You know which requirements you did not fully meet, and why.

If you cannot state the trade-off, you have not finished the problem - you have only made the tests pass.

## How to move through the collection

- **Follow the IDs.** The ordering is the progression. Filtering by topic is useful for targeted practice, but it is not a substitute for the sequence.
- **Spend longer on failures than on features.** Most of the learning is in the cases where your first design does not work.
- **Keep a notebook.** For each problem: the hard part, the decision you made, the evidence, and what you would do differently. Review it before starting the next band.
- **Re-solve selected problems.** Pick one problem from each band every few weeks and solve it again from scratch. The gap between attempts is the clearest measure of your growth.
- **Do not chase completion.** Twenty thousand problems is a lifetime of practice, not a checklist. Depth on a few hundred well-chosen problems is worth more than shallow contact with all of them.

## A note on language

All implementation is in Python so that the language is never the obstacle. The concepts transfer: the same cache, protocol, migration or consistency problem exists in Rust, C, JavaScript or Go. When a problem says "standard library only", that is a constraint on evidence and portability, not a claim that Python is the right tool for every production system.

The goal is that, by the end, an unfamiliar problem produces a structured response: clarify the requirement, identify the constraints, choose a design, implement the critical path, test the failure modes, measure the cost, and state the residual risk. That response is the real deliverable.
