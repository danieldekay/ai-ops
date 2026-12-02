# Lean delivery workflow (9 stages)

Detail for stages 1-9. Compact map lives in the parent SKILL.md.

## Stage 1 — Outcome selection

- Start from an existing or explicitly authorized GitHub outcome issue. Reuse existing issues; do not create parallel trackers.
- Product Lead determines, before any implementation:
  - What can users do today?
  - What should they be able to do afterward?
  - What already exists to reuse?
  - What is the minimum implementation?
  - How will delivery be demonstrated?

## Stage 2 — Scope minimization

Mandatory questions, answered in order:

1. Can the outcome be achieved without new code?
2. Can existing functionality be reused?
3. Is there a smaller change that delivers the same user value?
4. Is a new abstraction necessary NOW (concrete present-day requirement)?
5. Does every task contribute directly to acceptance?
6. Can the outcome ship independently in parts?
7. What is lost if the remaining work is deferred?

- Output: a concise implementation direction, not a comprehensive plan.
- One scope review suffices for routine changes. Additional passes are an exception, not a ritual.

## Stage 3 — OpenSpec contract

- Author the change artifact: user-facing outcome, current behavior, proposed change, requirements, explicit non-goals, observable acceptance criteria, compatibility/safety constraints, necessary implementation decisions.
- Small changes get short artifacts. Design docs record consequential decisions only.
- Acceptance criteria are FROZEN once approved for the delivery cycle.
- Material changes to frozen criteria require Product Lead reconsideration; product-scope changes require Human Owner approval.

## Stage 4 — Beads tasks

- Translate the OpenSpec change into a minimal task graph in Beads (the only authoritative task store; see `beads-coordination.md`).
- Each task carries: clear objective, OpenSpec change reference, bounded scope, relevant acceptance criteria, dependencies (only real execution constraints), ownership/status, and later a concise completion record.
- Size tasks: big enough for meaningful progress, small enough for independent verification. No microscopic or administrative subtasks.
- Sizing by change scale: small -> implement+test, verify. Medium -> backend, UI, integrated verify.

## Stage 5 — Crew execution

- Each agent identifies its role and loads the matching role reference before acting.
- Claim tasks via Beads before implementing. Reference Beads IDs in all Messenger communication and commits.
- Reserve shared files (Pi Messenger reserve) before editing them.
- Communicate interface decisions and blockers directly; persist decisions in OpenSpec; record progress and handovers in Beads.
- Release reservations on completion.
- One active outcome by default. Parallel agents only on independent tasks within that outcome, and only when parallelism actually reduces elapsed delivery time.

## Stage 6 — Acceptance

- Verifier issues a verdict: ACCEPTED | CHANGES REQUIRED | BLOCKED (see `role-verifier.md`).
- Every rejection cites: the violated requirement, the observed evidence, the minimum correction.
- Builder fixes valid blockers; invalid or optional findings are argued back with evidence, not silently absorbed.
- Optional improvements do NOT trigger another review cycle.
- Close implementation tasks when acceptance criteria plus local gates are satisfied.

## Stage 7 — Integration

- Use the existing Git/PR workflow. Do not invent a new integration process.
- Prefer one outcome per PR and small reviewable changes; integrate early.
- Cross-repo changes state explicit compatibility requirements.

## Stage 8 — Release

- Release Captain drives the distinct states: local acceptance -> integration acceptance -> staging verification -> production readiness -> production authorization -> deployment -> post-deployment verification. These are DISTINCT states, not labels.
- Reuse existing verification evidence rather than reproduce it.
- Stop and report the decision needed when human authorization is required (see `role-release-captain.md`).

## Stage 9 — Completion

- Record: delivered outcome, acceptance evidence, commit/PR, release status, remaining limitations.
- Archive the OpenSpec change per the repo's workflow.
- Close GitHub outcome issues only when their actual criteria are met; release-specific criteria keep the issue open until verified.
- Non-blocking findings are NOT auto-promoted to new work.
