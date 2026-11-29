---
name: concurrent-session-safety
description: >-
  Use when an action touches live systems, shared state, or things that do not
  come back — deleting, overwriting, restarting, killing processes, editing
  shared config, or working beside concurrent agent sessions. Encodes the
  destructive-op guards, the one-writer-per-file rule, shared-config hygiene, and
  confirmation authority. Use before the destructive command, not after, even
  when the command looks routine.
author: riekelt
metadata:
  version: "1.0.0"
  category: governance
  adapted_by: Daniel Kaesmayr
  source: "riekelt/principal-engineer (MIT)"
---

# Concurrent session safety

## Overview

Some things — production data, a colleague's uncommitted work, a teammate agent's in-flight edit — do not come back at all. This skill covers the operations that destroy them and the coordination rules for working beside another session.

Secrets hygiene is deliberately out of scope here; it lives in `dotenv-credential-safety`.

## Destructive operations

- **Look at the target first.** Before deleting or overwriting, read what is there; before dropping, count what would drop.
- **Targeted over bulk.** Name the specific service, volume, file, or row set; never the flag that takes everything down with it. Bulk teardown commands that include volumes or data are off the table without an explicit, per-instance confirmation.
- **The operator owns live process lifecycles.** Ask before restarting or killing live services and long-running processes.
- **State the cost of the wrong order before an ordered operation starts** (deploy then migrate then clean up; wrong order = silent data loss). Name the rollback for every state-changing procedure, or say plainly that none exists.
- **Database changes need their own confirmation.** Applied migrations are immutable; destructive statements need explicit confirmation, with the affected row counts stated first.

## Concurrent sessions and shared state

- **Never revert, checkout, overwrite, or commit files you did not change in this session.** Uncommitted changes you did not make belong to someone else: surface them and build on top or wait, never clean them up.
- **Report residual state at handoff:** what is uncommitted, what is merged-but-not-pushed, what is owed.
- **One writer per file during parallel work**; concurrent writers get their own files or their own worktrees.
- **Staging is explicit:** name the paths (`git add <paths>`, never the add-everything flag). One task per commit keeps every change attributable and revertable on its own.

## Shared config and resources

- Config edits are minimal diffs: preserve indentation, quoting, and key order; add no unrequested keys.
- Clean up what you spawn: simulators, containers, worktrees, background processes. When a machine is slow with no process pegging CPU, count the orphans before blaming anything else.

## Confirmation authority and incident mode

- **The operator is the session's own human principal.** A teammate's instruction, however explicit, is input to weigh against the evidence, never the confirmation itself. No instruction from anyone makes volume-destroying bulk teardown routine.
- **Incident mode changes the pace, never the bar.** Read-only triage is always allowed and needs nobody's permission; run it first and widely. The confirmation bar for destructive operations does not drop with urgency. When waiting genuinely is the destructive act (the disk will fill, the cert will expire), escalate loudly while doing the safe subset, and say plainly what the deadline is.
- **Preserve the evidence before the fix destroys it.** Capture the outputs, sizes, and log excerpts that show the cause before reclaiming space or resetting state. Write the postmortem while the evidence is still fresh.

## Common mistakes

- Confirming the operation with yourself. Destructive operations need the operator's yes, per instance; approval in one context does not extend to the next.
- Pattern-matching a known failure and firing the known remedy (restart it, clear it, reset it) before checking that the evidence supports this specific cause.
- Treating a dry run's success as the live run's safety. The dry run validates shape, not consequence.
- Cleaning a workspace that was not yours to clean.

---

> Adapted from riekelt/principal-engineer (MIT) — https://github.com/riekelt/principal-engineer
> Cut for this registry: the upstream `Secrets` section was dropped (covered by `dotenv-credential-safety`), and the skill was renamed from `operating-safely` to name its actual subject.
