---
name: verification-before-completion
description: Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before making any success claims; evidence before assertions always
author: Daniel Kaesmayr
metadata:
  version: "1.1.0"
  category: workflow
  adopted_from:
    repo: obra/superpowers
    path: skills/verification-before-completion
    commit: 2ce8aa15d05bd57213e6f746f953aafb7ded7a8b
    adopted_on: "2026-11-29"
---

# Verification Before Completion

## Overview

**Core principle:** Evidence before claims, always.

**Violating the letter of this rule is violating the spirit of this rule.**

## The Iron Law

```
NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE
```

If you haven't run the verification command in this message, you cannot claim it passes.

## The Gate Function

```
BEFORE claiming any status or expressing satisfaction:

1. IDENTIFY: What command proves this claim?
2. RUN: Execute the FULL command (fresh, complete)
3. READ: Full output, check exit code, count failures
4. VERIFY: Does output confirm the claim?
   - If NO: State actual status with evidence
   - If YES: State claim WITH evidence
5. ONLY THEN: Make the claim

Skip any step = lying, not verifying
```

## The Verification Chain

Three states, three separate pieces of evidence. Passing one is not passing
the next:

**Implemented (in the repo) is not deployed (live) is not externally verified
(checked in the external system).**

- Say which state you actually reached. "Committed and pushed" is a repo
  claim; "the workflow ran green" is a deploy claim; "I saw it in the running
  system" is a verification claim.
- Never let the strongest state you can justify stand in for the one the
  claim requires. A merged PR is not a deployed fix, and a deployed fix is
  not a proven one.

**The author of a change is the worst-placed person to verify it** —
dispatch an independent reviewer, or drive the surface yourself with fresh
eyes and the diff closed.

- Reading your own code back confirms your intent, not the behavior. Verification
  means exercising the thing: run it, call it, click it, break it on purpose.
- When no independent check is available, say so; a self-verified claim is
  weaker evidence and should be labeled as such.

**Downgrading the check silently is the failure; downgrading it visibly is a
decision.**

- If you cannot run the strong check (no environment, no credentials, no
  time), name the weaker check you ran instead and what it does not cover:
  `PARTIAL (ran unit tests only; no browser pass — deferred to <owner>)`.
- Equally, name the gate you skipped and who owns it. An unowned skipped gate
  is an untracked risk; a named one is a decision the owner can accept or
  reject.

## Common Failures

| Claim | Requires | Not Sufficient |
|-------|----------|----------------|
| Tests pass | Test command output: 0 failures | Previous run, "should pass" |
| Linter clean | Linter output: 0 errors | Partial check, extrapolation |
| Build succeeds | Build command: exit 0 | Linter passing, logs look good |
| Bug fixed | Test original symptom: passes | Code changed, assumed fixed |
| Regression test works | Red-green cycle verified | Test passes once |
| Agent completed | VCS diff shows changes | Agent reports "success" |
| Requirements met | Line-by-line checklist | Tests passing |

## Red Flags - STOP

- Using "should", "probably", "seems to"
- Expressing satisfaction before verification ("Great!", "Perfect!", "Done!", etc.)
- About to commit/push/PR without verification
- Trusting agent success reports
- Relying on partial verification
- Thinking "just this once"
- Tired and wanting work over
- **ANY wording implying success without having run verification**

## Rationalization Prevention

| Excuse | Reality |
|--------|---------|
| "Should work now" | RUN the verification |
| "I'm confident" | Confidence ≠ evidence |
| "Just this once" | No exceptions |
| "Linter passed" | Linter ≠ compiler |
| "Agent said success" | Verify independently |
| "I'm tired" | Exhaustion ≠ excuse |
| "Partial check is enough" | Partial proves nothing |
| "Different words so rule doesn't apply" | Spirit over letter |

## Key Patterns

**Tests:**
```
✅ [Run test command] [See: 34/34 pass] "All tests pass"
❌ "Should pass now" / "Looks correct"
```

**Regression tests (TDD Red-Green):**
```
✅ Write → Run (pass) → Revert fix → Run (MUST FAIL) → Restore → Run (pass)
❌ "I've written a regression test" (without red-green verification)
```

**Build:**
```
✅ [Run build] [See: exit 0] "Build passes"
❌ "Linter passed" (linter doesn't check compilation)
```

**Requirements:**
```
✅ Re-read plan → Create checklist → Verify each → Report gaps or completion
❌ "Tests pass, phase complete"
```

**Agent delegation:**
```
✅ Agent reports success → Check VCS diff → Verify changes → Report actual state
❌ Trust agent report
```

**Deployment / release:**
```
✅ Repo: committed + pushed (SHA) → Live: deploy run green (run id) → Verified: drove the surface on the target (what, when)
❌ "It's done" (merged and assumed live)
```

## When To Apply

**ALWAYS before:**
- ANY variation of success/completion claims
- ANY expression of satisfaction
- ANY positive statement about work state
- Committing, PR creation, task completion
- Moving to next task
- Delegating to agents

**Rule applies to:**
- Exact phrases
- Paraphrases and synonyms
- Implications of success
- ANY communication suggesting completion/correctness

## Provenance

Adopted into the ai-ops canonical registry on 2026-11-29 (previously an APM
dependency on `obra/superpowers`, commit `2ce8aa15`, installed at
`~/.agents/skills/verification-before-completion/`). The body is the upstream
method, kept verbatim except for `## The Verification Chain` (added) and a
deployment row in *Key Patterns*.

No longer a third-party dependency: it may now be edited in place here.
Changes require the normal publish flow — edit canonical, `publish-skill.sh
verification-before-completion` (or commit + `apm update --global --yes` +
`apm install -g --force`), then verify installed == canonical.

Related overlay: `evidence-before-claim` extends this gate to report-level
claims (counting instead of estimating).
