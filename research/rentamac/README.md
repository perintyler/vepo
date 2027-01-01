# Rented Mac (Rentamac)

Remote macOS machine for vepo builds, heavy tests and all timings, so the laptop stays free. Rental runs until about **22 December 2026**.

## Connect

```sh
ssh -F /Users/tyler/repos/vepo/research/rentamac/ssh_config rmac
```

- Host `gate1.rentamac.io`, port 28261, user `rentamac`, key auth with `~/.ssh/id_ed25519`.
- The host key is pinned in `known_hosts` here (SHA256:6Ty7M7rHcAf18iSmlFzlizW4l5Yo0BT+AncokkKHpuY); a mismatch refuses to connect. Don't disable that.
- Non-interactive commands: `ssh -F <config> -o BatchMode=yes rmac '<command>'`.
- Copy files: `scp -F <config> file rmac:~/work/<folder>/` or stream a tarball: `ssh -F <config> rmac 'cd ~/work/x && tar -czf - results' | tar -xzf - -C <local dir>`.
- Long jobs: start with `nohup <cmd> > ~/work/<folder>/run.log 2>&1 &` so they survive a dropped connection; check with `tail` later. (No tmux or brew installed.)

## Machine

Apple M-series (Mac18,5), 12 cores, ~150 GB free, macOS on APFS (case-insensitive). Installed: cargo/rustup, git (Xcode), Python 3.9. Not installed: brew, node, pnpm, jj, watchman. Install tools user-locally under your work folder.

## Rules (several sessions share it)

1. Work only under `~/work/<your-folder>`. Put repositories, worktrees, Slot pools and fixtures under a folder ending in `.noindex` so Spotlight doesn't index them (it skews timings).
2. Never touch other folders or processes. As of 15 December: `~/work/vepo`, `vepo-before`, `m.noindex`, `slot-*` belong to other sessions; `coldslot.noindex`, `deps-reuse*` to the trust-and-evidence session.
3. Before timing anything, check it's quiet:
   ```sh
   uptime; ps -axo pcpu,etime,command | sort -rn | head -6
   ```
   Wait if another benchmark, cargo build or test is running, or load is above ~1.5. Record the load next to every timing. Don't time two things at once.
4. Build vepo from a clean checkout so `vepo --version` shows `clean`; proof results need it.
5. Clean up: end vepo leases you started (`vepo -C <repo> lease ls`, then `lease end <name>`), stop your background jobs, and note what you left on disk and its size. Never run `vepo gc --all`.

## Before the rental ends

Copy any results you need back into `research/`, then delete large folders (kernel clones are ~26 GB). Cancel or let the plan lapse on the Rentamac site. Delete the local password note `/tmp/rent-a-mac-pw.txt` once SSH keys are confirmed working.
