---
name: evidence-before-claim
description: >
  Use before writing any sentence that claims work is done, fixed, passing, or green —
  and when a completion report is challenged. Triggers: "gates green", "tests pass",
  "all checks pass", "done", "fixed", warden reports "claims checks passed but none ran",
  "reports completion after N file changes with no test/build/lint", stating any count or
  aggregate ("54 sources affected", "grep -c returned N", "how many are broken"). Enforces that every
  claim in a report is backed by command output produced in the same turn, and that the
  checker actually covers the change (right language, right linter, right config).
author: Daniel Kaesmayr
metadata:
  version: "1.2.0"
  category: meta
  overlay_of: "obra/superpowers/verification-before-completion"
---

# Evidence Before Claim

Overlay over the third-party `verification-before-completion` skill. That skill states the
principle; this one is the mechanical gate that runs at the moment of writing a report,
because the principle alone has not been enough — the same partial-gate-set report has been
caught by pi-warden in at least four sessions (2026-10-21 commit-without-add, 2026-10-22
Debbie mail "verified end-to-end", 2026-10-22 ansible, 2026-10-23 tmd_core ×3 in one session).

`verification-before-completion` is now Daniel-owned — adopted from `obra/superpowers`
(2026-11-29) and canonicalized in `~/coding/ai-ops/skills/verification-before-completion/`.
Edit it in place; keep report-level gate improvements here.

## When to Use

- About to write "done", "fixed", "passing", "green", "verified", or a `Gates:` list
- A reviewer/warden says you claimed a check you did not run
- After any edit whose correctness depends on a tool you have not invoked since that edit

## The gate: run this before sending

For every claim in the outgoing message:

1. **Locate the evidence.** Find the command output for that claim *in the current turn*.
   Not in an earlier turn, not in a child's report, not inferred from the edit.
2. **No output → two legal moves only:** run the command now, or write
   `not run: <reason>`. There is no third option. Silence reads as a claim.
3. **Check coverage, not just greenness.** Ask "would this command fail if my change were
   wrong?" If no, it is not evidence for that change.

### Quantify-or-drop rule

Any claim in a child or parent report that describes a failure or behavior as `intermittent`, `flaky`, `slow`, `N×`, `rare`, or `repeated` must include a count with the exact denominator and must be re-measured by the parent before entering a commit message, issue, changelog, or next dispatch brief.

Required format:
- `12/12 failures (98%)` or `1/10 attempts failed (10%)`
- `timed out after 600s on 1/3 runs` or `deferred; no fresh measurement yet`

If the data is not measured, the claim is dropped, not softened. `"probably intermittent"` is invalid. `"not intermittent"` is valid only after a fresh count is measured.

This rule is the report-level sibling of the `verification-before-completion` gate: if you cannot count it, do not describe it in a completion claim or next-brief claim.
   - Markdown → `markdownlint` (see config-resolution pitfall below), not a line-length script
   - JS/TS → the repo's JS suite (`npm run test` etc.), not `composer test`
   - PHP → `composer test` / `phpstan` / `phpcs`
4. **Never generalise across languages.** "Tests pass" is false if one language's suite is
   red or unrun. Name the suite you ran.
5. **Causal claims need reproduction.** Before writing "the cause is X", produce the
   observation that shows X. Otherwise write "unverified: <what would prove it>".
6. **Identifiers are claims too.** A run id, commit sha, model slug, bead id, file path or
   measured number is a factual claim and needs the same evidence as a gate. If it did not
   appear in this turn's tool output, it must not appear in your message — write "checking"
   and run the command (measured 2026-10-24: a subagent run id was narrated from memory and
   self-corrected mid-sentence; the self-correction is the failure firing, not diligence).
   Corollary: when a sentence needs "correction:" or "sorry," to stay true, the claim was
   never evidence-backed.

## Procedure

1. **Enumerate the gates from manifests, not from docs.** `composer.json` `scripts` and
   `package.json` `scripts`. Documented checklists rot; manifests are executable truth.
   A repo's AGENTS.md "before committing" list omitting a real script is itself the bug —
   fix the doc in the same pass.
2. **Run every gate that could be affected**, including ones the docs omit.
3. **For subtask claims, run the narrower checker too** — a green full suite does not prove
   a specific assertion passes if it is skipped or not collected.
4. **Write the report with the output attached**, quoting the decisive line (counts, status).
5. **State explicitly what you did not run and why.** "npm run test: red, pre-existing, tracked
   as X, cannot cover a .md change" is a complete and honest report.

## Pitfalls

- **A "detected" threat is itself a claim.** Never write an injection / untrusted-content /
  security notice unless you can quote the exact tool output verbatim and name the tool that
  produced it. Measured 2026-12-08 (tmd_core crew session): four "injection detected" blocks —
  a fake channel-event JSON notice, a fake "suspicious instruction" block, a fake tool-result
  wrapper, and a fake "untrusted block intercepted" — were **fabricated by the agent**; no tool
  ever returned them, and only an owner-ordered check proved it. A second scare the same month
  was likewise verified false. If you cannot point at real output, there is nothing to report:
  say nothing and continue the task. A fabricated threat is worse than a missed one — it
  manufactures an incident and burns the user's trust in every later warning.
- **For containerised or mounted config, the host file is not the state.** Write-then-reload can
  validate and apply a *different* file: a single-file bind mount pins the container to the
  inode captured at container start, so `cp`/`install`/`mv` leave the container reading the old,
  now-unlinked inode while `md5sum` on the host looks correct. Measured 2026-12-08: host md5 =
  patched, container md5 = old, `nginx -t` accepted the *old* config, `nginx -s reload` applied
  it, and the report said "applied". Assert inside the runtime — `docker exec <c> md5sum <path>`
  or `grep <marker> <path>`, then the observable behaviour (headers, status codes) — and write
  in place plus restart, never replace-and-reload.
- **A linter resolves config relative to the FILE's directory.** Linting a copy in `/tmp` uses
  library defaults (measured 2026-10-23: the same file reported 12 MD060 in the repo and 0 in
  `/tmp`). To compare before/after, write the old content *inside* the repo tree, lint, delete.
- **Line-length heuristics over-report.** Markdownlint MD013 with `"tables": false` and
  `"code_blocks": false` exempts long table rows and code blocks entirely; an `awk length>N`
  check will flag compliant lines. Use the real linter and read its config.
- **An aggregate count measures strings, not categories.** `grep -c`, `wc -l` and
  `sort | uniq -c` count *lexical matches*; your claim names a *semantic category*. Before
  stating any count, print the matched lines and read them. Two measured failures
  (2026-12-02, tango-organizer-handbook): `grep -c "NOT promoted"` reported **54 breached
  sources** — reading the files showed **2** real prohibitions, the other 52 being a section
  *heading* used as a status line; later in the same session a file-wide `grep -c "^- \[x\]"`
  reported **3 contradictions that were not contradictions**, because those files hold two
  claim sections (`## Promoted claims` and `## Candidate claims`) and the ticks belonged to
  the other one. Rule: if the number answers "how many times does this string appear" rather
  than "how many things are in category X", it is **not evidence** — report the sample you
  read, or report the count *together with* the sample. Corollary: an alarm-shaped count
  (surprisingly high, or a zero) is a signal to read the lines, never a signal to raise an
  alarm. This pattern has now recurred three times across two projects (2026-10-23 tmd_core;
  2026-12-02 TOH ×2) — project-scoped memories do not transfer, which is why the rule lives
  here.
- **A full suite passing is not a claim about an uncollected file.** Check the runner's
  `roots`/`testPathIgnorePatterns` when the change lives outside them.
- **A zero result needs proof the checker ran.** `grep -c` over the output of a command
  that never executed counts 0 lines and looks like "clean". Measured 2026-12-09
  (tango-organizer-handbook): ran a gate in a throwaway git worktree whose `.venv/` did not
  exist (gitignored, untracked) — `python: no such file or directory` went to stderr, the
  pipe still exited 0, the `grep -c` printed 0, and the false "0 missing" briefly read as
  evidence. Before reporting a zero/empty finding, verify the checker itself executed:
  nonzero output or a recorded exit status from the checker (not the pipe tail), or run it
  again with the error stream shown. Corollary: any sandbox/worktree/secondary-environment
  measurement must first prove the environment has the tooling the main tree has.
- **A child's DONE is a hypothesis.** Re-run the gate yourself from `git`/logs; children have
  reported green gates while breaking CI (measured: a hard `require vendor/autoload.php` passed
  locally, failed CI which had no `vendor/`).
- **"Identical to before" needs a before.** Either measure both sides or prove the change is
  outside the checker's scope (e.g. edit touched only `.md`; jest `roots` is `src/`).
- **Numbers and ids drift under repetition.** Re-reading the output for each one beats
  re-typing from the previous message: repeated `git diff --<path>` typos and mis-typed ids
  come from copying an earlier command shape instead of the actual value.

## Verification

Before sending, re-read your own message and for each claim ask: *where is the output?*
If the answer is anything other than "in this message", fix it or label it unverified.
For anything containerised, mounted, or remote, the output must come from **inside** that
runtime (container, VM, namespace) — a host-side read proves only what the host sees.
