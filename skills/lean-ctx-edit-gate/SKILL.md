---
name: lean-ctx-edit-gate
description: >
  Overlay on the third-party lean-ctx skill (yvgude/lean-ctx) for the
  ctx_patch/ctx_edit freshness gate. Use when an edit fails with
  "RETRYABLE — File modified since read" or "RETRYABLE — Edit without read",
  when a file was just "seen" via ctx_shell (sed/awk), grep output, or pi-lens
  and the next patch is still refused, or when the second consecutive patch to
  the same file fails even though the first succeeded.
---

# lean-ctx edit gate

## When to Use

Any `ctx_patch`/`ctx_edit` rejection of the "File modified since read" /
"Edit without read" family. Validated repeatedly across tmd_theme (2026-10-26
through 2026-11-26) and hermes-scout #132 (2026-12-08).

## Pitfalls

- **Only a registered read tool refreshes the gate.** `ctx_read`, and the
  native `read` tool, register a read. Output seen through `ctx_shell`
  (sed/awk), `ctx_grep`, or pi-lens widened-range displays does NOT — the next
  patch fails even though the content is in context.
- **After your OWN successful patch, the recorded read goes stale for the NEXT
  patch on the same file.** Re-read via `ctx_read` (e.g. `mode="lines:N-M"` on
  the exact region) before the second patch.
- **Treat a failed patch as NOT applied.** Never blind-retry the same payload;
  re-read, confirm the region state, then re-apply.
- **Native edits need a native read** (or a fresh registered read) — ctx reads
  count only for ctx writes.

## Verification

- `ctx_patch` returns "patched <file>: N lines" instead of RETRYABLE.
