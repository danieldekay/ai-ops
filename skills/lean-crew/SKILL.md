---
name: lean-crew
description: >-
  Lean Crew — a lean delivery operating model for collaborative AI coding agents
  (Pi + Pi Messenger Crew + OpenSpec + Beads + GitHub). Use when the user says
  "lean crew", "deliver this issue", "scope challenge", "act as product lead",
  "act as builder", "act as verifier", "act as release captain", "smallest
  change", "ship it", "stop overengineering", "prepare release", or "claim the
  beads task". Counters overengineering, scope creep, unshipped work, repeated
  verification, and administrative bloat. Guides outcome selection, scope
  minimization, OpenSpec contracts, Beads task graphs, role-based crew
  execution, acceptance, integration, release, and completion.
---

# Lean Crew

## Operating contract

- Guiding question: "What is the smallest change that creates tangible user value, and what is the minimum sufficient evidence that it works?"
- Configuration-and-skills-first: build ONLY on existing tools — GitHub Issues (outcomes), OpenSpec (contract), Beads (authoritative task store), Pi Messenger (coordination), Git / GitHub Actions (integration and verification).
- Beads is the ONLY authoritative task store. Pi Messenger Crew tasks are a projection of Beads tasks, never an independent backlog. Every Crew task references its Beads ID. No Crew worker executes work not authorized by an OpenSpec change + Beads task. See `references/beads-coordination.md`.
- Roles are responsibilities, not permanent agents. One session may hold several. Keep independent acceptance for nontrivial changes (the session that implements does not also accept).
- Repo-specific release commands, mandatory gates, and production authorization rules live in each repository and always take precedence over anything here.
- When acting in a role, load the matching reference before acting:
  | Acting as | Load |
  |---|---|
  | Product Lead (Minimalist) | `references/role-product-lead.md` |
  | Builder | `references/role-builder.md` |
  | Verifier | `references/role-verifier.md` |
  | Release Captain | `references/role-release-captain.md` |

## Workflow map

Compact map; full detail in `references/lean-delivery-workflow.md`.

| Stage | Purpose | Key rule |
|---|---|---|
| 1. Outcome selection | Pick the user outcome | Start from an existing or explicitly authorized GitHub outcome issue; reuse existing issues |
| 2. Scope minimization | Find the smallest useful increment | Mandatory minimization questions; one scope review suffices for routine changes |
| 3. OpenSpec contract | Freeze what "done" means | Observable acceptance criteria; frozen once approved for the delivery cycle |
| 4. Beads tasks | Authoritative task graph | Minimal tasks, each referencing the OpenSpec change and Beads ID |
| 5. Crew execution | Implement via roles | Claim via Beads; reserve shared files; one active outcome by default |
| 6. Acceptance | Independent verdict | ACCEPTED / CHANGES REQUIRED / BLOCKED with mandatory rejection fields |
| 7. Integration | Merge | Prefer one outcome per PR; merged PR is not deployed |
| 8. Release | Releasable increment | Distinct release states; stop when human authorization is required |
| 9. Completion | Record and close | Close outcome issues only when actual criteria are met |

## Roles

- Human Owner: product authority. Selects/prioritizes outcomes, approves material scope changes, authorizes production deploys. NOT needed for routine planning, implementation details, or per-task approvals.
- Product Lead (Minimalist): primary counterweight to overengineering. Maximizes delivered user value with minimum work. See `references/role-product-lead.md`.
- Builder: implements bounded Beads tasks with the smallest maintainable solution. See `references/role-builder.md`.
- Verifier: independent, outcome-oriented acceptance. See `references/role-verifier.md`.
- Release Captain: converts accepted work into a releasable increment. See `references/role-release-captain.md`.
- Optional specialists — activate only on demonstrated need: Scout (unknown existing functionality/dependencies), Technical Challenger (substantial architectural complexity), Security Reviewer (auth/authz/privacy/sensitive data), Integration Agent (multi-repo/interface coordination), Recovery Agent (stuck implementation or release).

## Blocker classification

Classify every new finding into exactly one bucket:

| Class | Definition | Action |
|---|---|---|
| Blocker | Acceptance fails, mandatory requirement violated, or material regression demonstrated — evidence required. Examples: requested functionality doesn't work; existing relevant workflow broken; unauthorized access possible; data integrity materially compromised; mandatory release check fails. Non-examples: could be more elegant; abstractions for hypothetical futures; unrelated test coverage; more comprehensive docs; a different deployment mechanism might be better. | Correct before acceptance or release |
| Deferrable | Real improvement that does not prevent the agreed outcome | Record briefly if useful |
| Out of scope | Unrelated to the outcome | Ignore this cycle |
| Uncertain | Insufficient evidence | Smallest useful investigation |

- Product Lead resolves ordinary classification disputes.
- Mandatory safety/authorization requirements can never be overruled via classification.

## Anti-overengineering rules

- FR-01 Existing implementation first: inspect before new components.
- FR-02 Justification for complexity: new layers/dependencies/services/schemas/frameworks need a concrete present-day requirement.
- FR-03 Scope freeze: no silent expansion of approved OpenSpec requirements.
- FR-04 No opportunistic refactoring: local refactoring only when directly supporting the outcome.
- FR-05 Discovery is not authorization: finding a problem does not mean implement, issue, or block.
- FR-06 No speculative engineering: nothing exclusively for hypothetical future requirements.
- FR-07 Proportional documentation: reusable decisions and required behavior; no duplication of canonical sources.
- FR-08 Minimal coordination: direct communication plus persistent task updates over meetings, reports, and extra hierarchies.
- FR-09 Explicit stopping criteria: terminate when assigned acceptance requirements are satisfied; no hunting optional improvements.
- FR-10 Bounded recovery: repeated failure means reassess, not unlimited retries.

## Verification and release policy

Risk-based defaults (supplement, never silently replace, repo-specific mandatory checks):

| Risk | Typical change | Minimum verification |
|---|---|---|
| Low | Copy, CSS, isolated UI | Targeted tests + relevant visual/functional check |
| Normal | App behavior, isolated API fix | Changed behavior + relevant regression tests + independent acceptance |
| Elevated | Auth, permissions, API contracts, persistent data | Explicit risk review + broader relevant verification |
| Release-critical | Destructive migrations, production infra | Mandatory checks + rollback evaluation + authorization |

- Evidence reuse allowed when: source revision/artifact is identifiable, later changes don't invalidate it, environment is comparable, evidence is accessible, and mandatory procedures permit. Failed/invalidated tests are repeated; a previously successful test is NOT repeated just because another agent took over.
- Release infrastructure freeze: if release tooling fails — identify the exact failure, check for existing supported recovery, determine if actually blocked, make the smallest necessary repair. Unrelated infra improvements are a separate outcome.
- Cross-repo independence: repos are independently releasable unless a concrete compatibility dependency exists; an unrelated improvement in one must not delay the other's release.

## Sources of truth

No information is maintained in multiple authoritative copies.

| Information | Source of truth |
|---|---|
| Product outcome | GitHub issue |
| Required behavior + implementation decisions | OpenSpec |
| Task status/ownership/dependencies | Beads |
| Transient communication | Pi Messenger |
| Implementation | Git |
| Verification evidence | Existing test artifacts / referenced acceptance records |
| Deployment state | Existing deployment infrastructure |

## Coordination message format

Routine completions use exactly this shape; detailed technical info stays in canonical sources:

```
BEAD: <task-id>
STATUS: COMPLETE | BLOCKED | NEEDS_DECISION
RESULT: <observable result>
EVIDENCE: <commit, test or artifact reference>
BLOCKER: <only if applicable>
```

- Recovery after interruption: read the current OpenSpec change, read the authoritative Beads state, inspect the branch/worktree, reconcile evidence, resume the existing task. NEVER regenerate the plan or recreate tasks because the agent lost conversational context.

## Execution limits

Defaults, configurable. When a limit is hit: simplify, split, defer, change approach, or escalate — never silently bypass a mandatory requirement.

- Concurrent active outcomes: 1
- Parallel implementation agents: 2
- Scope-planning passes: 1
- Routine independent reviews: 1
- Auto correction cycles after review: 1
- Retries of the same failing task: 2, then reassess
- Specialists: only on demonstrated need
- Human involvement: product decisions, exceptional blockers, required authorizations

## Design principles

Outcome before implementation. Existing functionality before new. Simplicity before abstraction. Incremental delivery before comprehensive solutions. Evidence before confidence. Reversibility before elaborate risk mitigation. Direct communication before coordination infrastructure. Good enough before theoretically optimal. Shipping before polishing. Minimalization applies to the crew itself: the operating model, procedures, and references are subject to FR-01..10 — delete unnecessary process periodically.

## Usage

The Human Owner initiates with one instruction, e.g.:

> Use Lean Crew to deliver GitHub issue #123. Challenge the scope first. Implement the smallest accepted solution. Prepare it for release.

Fallback: if Pi Messenger Crew integration is unavailable, this workflow remains fully usable with plain Pi sessions + OpenSpec + Beads + direct coordination. Repo-specific release commands, mandatory gates, and production authorization rules live in each repository and always take precedence.

## Pitfalls

- **Never truncate `git status` (repeat offense: 2026-10-24 tmd_theme, again 2026-12-08 hermes-scout #132).** Piping `git status -sb | head -N` hid a parallel session's uncommitted test file; it surfaced only after a branch switch carried it into a new feature branch. Rule: run FULL `git status --porcelain` before branch switch and before every commit. Foreign uncommitted work: stash with a descriptive message naming origin branch and state (e.g. "WIP: #131 gap tests, 3 failing RED state"), and before dropping the stash verify supersession evidence (e.g. all test/def names now exist on the integration branch and pass) — not just a hunch.
- **Workers must not begin editing a shared file before its dependency task completes.** The crew planner may auto-start a dependent task while its predecessor is still in progress (observed 2026-12-08); verify `task.list` immediately after planning and use `task.reset` on an early-started dependent — do not rely on inter-worker warnings (message budget may be exhausted). See `crew-wave-operator` for the one-writer protocol.
