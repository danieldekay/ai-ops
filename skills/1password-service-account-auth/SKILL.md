---
name: "1password-service-account-auth"
description: "Load, validate, and troubleshoot the 1Password service-account token flow used by Ansible control-plane repos (hermes-vps, g12 ansible) for community.general.onepassword lookups. ALSO use for ANY op read from an agent shell (any harness, any repo) — the SA token is the default for automation; personal sign-in is only for editing items or rotating tokens. Triggers: a playbook needs secrets from 1Password, any 'op item get/read' in an agent shell, the SA token is missing/expired/403ing, `op service-account create` 400s, or secret-write tasks silently skip. SA creation is retired — tokens are rotated in the web UI."
version: 6
created: "2026-09-20"
updated: "2026-12-19"
---

## When to Use
ALL op reads from agent shells (any harness, any repo) must use the SA token — personal-session Touch-ID prompts stall work when Daniel is away (recurring correction: 2026-12-02 'op service account!!!!' and 2026-12-07 CrowdSec incident). Personal sign-in only for editing 1Password items or web-UI token rotation.

Ansible repo consumes secrets via the community.general.onepassword lookup backed by a Keychain-cached service-account token (pattern: setup-op-service-account.sh + load-op-token.sh + a run wrapper that sources the loader). Triggers: 'No valid 1Password service-account token', 403 on lookups, `op service-account create` failing with HTTP 400 'The structure of request was invalid', secret-write tasks skipped in the recap, rotating the token, or debugging why a secret never reached the host.

## Procedure
1. Confirm the model: a personal op session and the SA token env var are MUTUALLY EXCLUSIVE. Automation uses the SA token only; token rotation or editing vault items uses a personal session only.
2. CAP RULE (2026-11-13): 1Password caps service accounts (~100); expired but un-revoked SAs still count against the cap, and `op service-account create` then fails HTTP 400 'The structure of request was invalid' (server-side cap hit — NOT a CLI or script bug). NEVER create SAs for ansible: the ansible repo's scripts/setup-op-service-account.sh no longer has a create path and exits with rotation guidance if --expires-in is passed.
3. Fresh-token path = web-UI ROTATION of the durable SA (new token, same SA, same permissions, consumes no cap slot; CLI-issued tokens cannot be re-minted): start.1password.com → Developer → Service accounts → 'Ansible Automation' → Rotate Token → Expire existing token: now → confirm by typing the SA name → 'Save in 1Password' as item 'Ansible Automation Token' (vault Infrastructure).
4. Pick up locally with NO eval prelude: `bash scripts/setup-op-service-account.sh --force` — fetches the rotated token from the vault item (personal/desktop session; one Touch ID approval from an agent shell works) and caches it in the macOS Keychain. Never use `eval "$(op signin)"` from pi agent shells: the shell guard blocks eval/source at command position and env never persists across shell calls.
5. Validate with a real item read (op whoami is NOT proof for an SA): `bash scripts/validate-op-token.sh` — loads the token and probes a length-only field read in the Infrastructure vault; PASS means the token passes real reads.
6. Load: source scripts/load-op-token.sh — it validates the Keychain entry by an ITEM READ (op read redirected to null), never op whoami, then exports the SA token env var. The playbook wrapper sources it automatically. Outside the ansible repo, read the Keychain entry directly: `security find-generic-password -s "ansible-op-svc-token" -a "$USER" -w`.
7. Troubleshoot 403s: stale tokens still whoami then 403 on reads — the fix is a web-UI token ROTATION (not a new SA). A 403 from 'op vault list' is normal for SAs; probe item reads instead.
8. When a secret-write task is skipped in the recap: check (a) the group_vars file actually loads — Ansible only loads group_vars/<name>.yml when an inventory group <name> exists; nest the host under that group, (b) the lookup's field name matches the item (Login items store the secret in their credential field), (c) the var is used so no default('') masks the skip.

## Pitfalls
- 1Password web-UI "move to vault" does NOT move — it creates a COPY with a NEW UUID (verified 2026-12-19: OpenRouter hermes item). After any vault move, re-enumerate item IDs in the target vault (op item list by title) and repoint lookups to the new UUID; treat the source-vault original as a dead duplicate.
- Service-account tokens are single-vault scoped: lookups into any other vault fail 403 (or "isn't a vault in this account" for name-based lookups). The loader script's scope comment is authoritative — check it before diagnosing.
- A successful desktop-fallback `op read` does NOT prove the ansible lookup will work — diagnose lookup failures inside the lookup env (runner/SA token), never with a manual op read that may ride the personal session. Discriminator: "playbook lookup fails but manual probe works" = scope or auth-path mismatch, not a dead token.
- When a replacement secret lands as a NEW item, update the item UUID in group_vars (old UUID stays valid-looking but points at the dead/expired item).
- op whoami is NOT proof for a service account — stale/ACL-broken tokens pass whoami then 403 every read mid-playbook.
- `op service-account create` 400 'The structure of request was invalid' = SA CAP REACHED, not bad args. Fix: revoke dead SAs in the web UI (Developer → Service accounts), and never mint new ones for ansible.
- Item reads can work via desktop CLI integration even when `op whoami` says 'account is not signed in' — don't diagnose from whoami alone; probe a real item read.
- In pi agent shells, eval/source at command position is permanently blocked and env does not persist across shell invocations — never write one-off /tmp wrapper scripts; the repo scripts handle the personal sign-in internally.
- Non-tty concealed reads: `op item get <id> --fields password --reveal` prints EMPTY in agent shells (no TTY for the reveal prompt). Read CONCEALED fields via `op item get <id> --vault <v> --format json | jq -r '.fields[] | select(.label=="password") | .value'` instead (validated 2026-12-30).
- SA-scoped reads REQUIRE `--vault <name>` on every item get — otherwise "a vault query must be provided when this command is called by a service account".
- Schema-odd items (custom SSH-key items etc.) can make plain `op item get` fail with "'private_key' isn't a field" — fall back to `op read "op://<vault>/<item>/<field>"` per field, or a personal session.
- An all-ok play recap can still be silently broken: `when: (var | default('')) | length > 0` skips tasks when the var is undefined — a missing inventory group for the group_vars file is the classic cause.
- Never print or log the token or secret value: verify by length only (wc -c) and by owner/mode on the destination file.

## Verification
1. source scripts/load-op-token.sh exits 0 and reports loading from the macOS Keychain.
2. Piping the item field read through wc -c shows a non-empty length consistent with the stored secret.
3. The config playbook recap shows the secret task ran (not skipped) and the destination file is owned by the target user with mode 0600.
4. The host debug probe resolves the variable to a non-empty length (never print the value).