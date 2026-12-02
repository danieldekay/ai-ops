# Beads coordination

Beads is the ONLY authoritative task store. Pi Messenger Crew tasks are a projection of Beads tasks, never an independent backlog.

## Core commands

- `bd ready` — find claimable work.
- `bd show <id>` — read a task's full state before acting on it.
- `bd update <id> --claim` — claim before implementing.
- `bd close <id>` — close with a concise completion record.
- Follow the repo's `bd prime` guidance for repo-specific conventions.

## Task graph rules (stage 4)

- Every OpenSpec change translates into a minimal task graph.
- Each task: clear objective, OpenSpec change reference, bounded scope, relevant acceptance criteria, dependencies (only real execution constraints), ownership/status, completion record.
- Big enough for meaningful progress, small enough for independent verification. No microscopic or administrative subtasks.

## Claiming etiquette

- Claim before implementing; never work an unclaimed task in parallel with its claimant.
- Reference the Beads ID in all communication and commits.
- Release the reservation on completion or handover.

## Handover records

Before stopping, write into the Beads task:

- Current progress (what is done, with evidence references)
- Blockers (with the SKILL.md classification)
- Next action for whoever picks it up

## Crew task projection

- Each Pi Messenger Crew task MUST reference its Beads ID.
- Crew tasks never become an independent backlog; no work exists in Crew that does not exist in Beads.
- If the installed Messenger version cannot reliably support the mapping, use Messenger for communication only and execute directly from Beads.

## Restart recovery

After interruption, in order:

1. Read the current OpenSpec change.
2. Read the authoritative Beads state.
3. Inspect branch/worktree (git status, diff).
4. Reconcile evidence with task state.
5. Resume the existing task.

NEVER regenerate the plan or recreate tasks because the agent lost conversational context. The plan lives in OpenSpec + Beads, not in any session's memory.
