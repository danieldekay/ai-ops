---
name: "netcup-vps-boot-recovery"
description: "Recover a netcup VPS that fails to boot after an OS patch batch: diagnose 'no filesystem found' at GRUB as a broken initramfs, fall back to the previous kernel via GRUB Advanced, repair via netcup rescue system + chroot update-initramfs, then verify and hand GRUB back to the new kernel. Use when a VPS hangs after reboot (no SSH/ICMP/443), when GRUB shows 'no filesystem found' / 'VFS cannot open root device', when a kernel upgrade was followed by a boot failure, or when planning a risky kernel update on a netcup box."
version: 1
created: "2026-12-19"
updated: "2026-12-19"
---

## When to Use
- VPS unreachable after a reboot that followed an apt/dist-upgrade with a kernel bump (no SSH timeout-refused difference: all ports time out, ping dead, 443 dead).
- GRUB/console shows "no filesystem found", "VFS: Cannot open root device", or an initramfs-related hang.
- Daniel reports a boot failure and the netcup web console is available; root access lives in 1Password `Infrastructure` → `SRV <host> - root-access` (console/rescue only).

## Procedure
1. Triage remotely first: probe SSH (22), ICMP, and one service port (443). All silent for >5 min after a clean `systemctl reboot` = boot-stage hang, not a service problem. Keep the polling loop bounded (~10 min max), then escalate to the console — do not idle-watch.
2. Ask Daniel what the console shows. Differential: fsck progress on the root volume (wait it out) / GRUB menu (proceed) / kernel panic (boot previous kernel).
3. "No filesystem found" at GRUB after a kernel bump = broken initramfs for the NEW kernel, not fs corruption. The old kernel's initramfs is intact.
4. Console recovery without rescue: GRUB → Advanced options → boot the PREVIOUS kernel (the one that ran before the patch window). Proves the rootfs is intact.
5. Console recovery with rescue (host key changes every rescue boot — accept knowingly after out-of-band confirmation): start the netcup rescue system from the panel, note its root password, then SSH in. Rescue does NOT accept pre-provisioned pubkeys.
6. Repair from rescue: `mount /dev/vdaX /mnt` (root partition per lsblk; netcup typically vda4 root, vda3 /boot), bind-mount /dev /proc /sys, `chroot /mnt`, then `update-initramfs -u -k all`. Purge the oldest kernel first if /boot is tight (`df -h /boot`).
7. Unmount, exit rescue, reboot from disk. Verify: `uname -r` = new kernel, `systemctl --failed` empty, `cat /var/run/reboot-required` absent, key services active.
8. Reconcile via IaC after recovery: re-run the OS-update playbook (e.g. `ops-update-os.yml`) so the runner records a clean artifact — it also purges superseded kernels and regenerates GRUB ("Found initrd image: <new>" confirms a valid initramfs is registered).
9. Repoint local artifacts: sshfs mounts die on reboot — kill the pegged sshfs process and remount with the exact original options (never retry through a pegged mount).

## Pitfalls
- Root cause is almost always a hidden `update-initramfs`/postinst hook failure during the patch batch — NEVER filter apt kernel-install output through grep/tail; read the full run (see debian-suite-upgrade skill).
- /boot being not-full does NOT rule out initramfs failure (162/944M was fine) — hook failures are the common cause.
- The netcup rescue system changes the SSH host key every boot; a strict-checking failure right after "box down" is EXPECTED in rescue context — verify out-of-band at the console before accepting.
- Rescue pubkey auth fails: it needs the panel-set password. Either Daniel runs the chroot block at the console, or the password goes through a secrets channel — never chat plaintext.
- A gateway/agent may still 401 after "restart" if the test raced the restart — compare `systemctl show <unit> -p ActiveEnterTimestamp,MainPID` against when the config actually landed before diagnosing stale processes.
- sshfs mounts on the operator Mac do not survive the VPS reboot; repoint (kill + remount), do not retry.

## Verification
1. `uname -r` shows the target kernel; `systemctl --failed` is empty.
2. `dpkg -l 'linux-image*'` shows exactly the intended kernel set; GRUB config lists the new initrd.
3. `ops-update-os.yml` (or equivalent) applied via runner with artifact ID; recap shows the purge of superseded kernels.
4. End-to-end: agent platform (Telegram/dashboard) answers a real test message; outbound `curl -I https://github.com` = 200; DNS resolves.
5. Local mount repointed: `/etc/hostname` through the sshfs mount reads the VPS hostname.
