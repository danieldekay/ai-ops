---
name: docker-helper-host-config-edit
description: Edit root-owned config files on remote servers (G12 VPS et al.) when the ssh user has no passwordless sudo — write through a privileged docker helper container with file-based blocks, never inline sed. Use when a host path under /opt/services, /etc or similar is root-owned and an edit is needed, when sed quoting mangles escapes/backslashes/apostrophes, or when nginx/daemon configs need validate-then-reload.
---

# Edit root-owned host configs via a docker helper container

## When to Use

- A config file on a remote host is root-owned (e.g. `/opt/services/tmd-wordpress/nginx/default.conf`) and the ssh user has no passwordless sudo (`sudo -n true` fails).
- Any edit to daemon configs (nginx, docker-compose fragments, systemd units) that must survive quoting: regex, `\d`, apostrophes, `§`, arrows.
- Proven on G12 (v220251147283395319.ultrasrv.de): nginx 301 sitemap rule, tmd_core#207, 2026-12-08.

## Procedure

1. **Confirm access route**: `ls -la <path>` (root-owned?) + `sudo -n true` (fails?). The ssh user is usually in the `docker` group — that is the authorized write channel; no sudo needed.
2. **Backup first, in the same helper container**: `docker run --rm -v <dir>:/cfg alpine sh -c 'cp /cfg/<file>.conf /cfg/<file>.conf.bak-$(date +%Y%m%d)'` (host timestamped sibling, as validated: `default.conf.bak-20261208`).
3. **Build the insertion/replacement block as a LOCAL FILE** and transfer it base64-encoded:
   - Locally: `printf '%s\n' 'line1' 'line2' > /tmp/block.txt` — printf-quoted strings keep apostrophes safe; backslashes pass through.
   - Ship it: `B64=$(base64 -i /tmp/block.txt | tr -d '\n'); ssh host "echo $B64 | base64 -d > /home/<user>/block.txt"`.
4. **Insert with awk reading the block file** (never inline `sed` — sed i/a commands and in-pattern escapes mangle `\d`, `.` and quotes; two attempts were burned proving this):
   ```sh
   docker run --rm -v <dir>:/cfg -v /home/<user>:/ins alpine sh -c \
     'cp /cfg/<file>.bak /cfg/<file>.conf && awk "/ANCHOR-REGEX/{print; while ((getline line < \"/ins/block.txt\") > 0) print line; next} {print}" /cfg/<file>.conf > /cfg/.new && mv /cfg/.new /cfg/<file>.conf'
   ```
   Anchor on a stable, unique line (e.g. an existing location block). Verify with `grep -n -A3 ANCHOR` inside the same call.
5. **Validate BEFORE reload**: `docker exec <container> nginx -t` (or the daemon's config check). Only then `nginx -s reload`.
6. **Verify the behavior live through the full chain** (Cloudflare in front counts): curl the affected endpoints and check status/location headers — config reload ≠ behavior until proven through the proxy.
7. Clean up the transferred block file on the host; keep the backup.

## Pitfalls

- **Inline sed with regex escapes is a trap**: `\d` loses its backslash, `\x27` artifacts appear in comments, `\.` loses the dot. Never build the block inside sed; use printf+base64+awk.
- The bind-mounted file is edited IN PLACE — a failed `mv` can leave the live config missing. Always restore from the `.bak` and re-insert rather than hand-patching a broken file.
- `docker exec` on WP/app containers runs as **root**: files created there (installed plugins, /tmp reports) are root-owned and break later updates by the runtime user (www-data). Always `chown -R <runtime-uid>:<runtime-gid>` after root-side writes (validated: uid 33 on tmd-wordpress).
- `rename()` across container filesystems fails silently (different mounts, e.g. /tmp → /var/www): use `cp -a` for placement, never cross-filesystem rename.
- wp-cli is often NOT in the app image — check `which wp` before reaching for it; PHP scripts via `docker exec -i <wp> php` (base64-piped) are the reliable channel.

## Verification

- `grep -n` shows the intended block verbatim (backslashes intact) after insertion.
- Daemon config check passes (`nginx -t`) before any reload.
- Live curl through the public hostname shows the expected status/location after reload.
- Backup file exists next to the original with the same owner.
