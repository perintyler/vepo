# 12 — Landscape: Execution Isolation & Sandboxes (as of 2026-12-10)

Scope: tools and OS primitives that compete with or sit underneath vepo's **execution layer**: `mac-skeleton` (APFS `clonefile` warm skeletons plus Seatbelt `sandbox-exec`), `linux-overlay` (overlayfs plus mount/net namespaces), and `mac-vm` (Lima).

**Evidence legend:** **[V]** verified from a primary source: vendor docs, the repo itself, GitHub API metadata, or a local check on this machine. **[3P]** third-party write-up or benchmark. **[Vendor]** a vendor's own claim that nobody else has confirmed. **[I]** my inference. Star counts and push dates came from the GitHub API on 2026-12-10.

---

## 1. Summary table

| Tool | Isolation model | Startup / fork | Deps & build cache | Port / DB / service isolation | Platform | Pricing | Maturity (Dec 2026) |
|---|---|---|---|---|---|---|---|
| **Dagger `container-use`** | Container per agent (Dagger engine) + git branch per env; MCP server | Seconds [I] | Container layer cache | Strong (own container network/processes) | Linux, macOS (via Docker VM) | Free, Apache-2.0 | **ARCHIVED 2026-12-03** [V]. Last release v0.4.2 (Aug 2025). 4.1k stars |
| **Turso AgentFS** | SQLite-backed CoW delta over a read-only host base. FUSE (Linux), NFS (macOS). `agentfs run` sandbox is "experimental" | ms-scale mount [Vendor] | Base layer is read-through. First write copies the whole file into the delta | None (FS only) | Linux, macOS | Free, MIT | **BETA** [V]. 3.6k stars |
| **camelFS / camelRun** (camelAI) | Cloud: read-only FUSE lower (CAS manifest, lazy fetch) + tmpfs upper + kernel overlayfs, inside Cloudflare Containers microVMs | Fork is metadata-only. Writes ~45 ms (tmpfs) vs ~415 ms (FUSE) [Vendor] | CAS blob dedup | Per-container VM [Vendor] | Cloud (Cloudflare) or self-hosted Workers | $0.18/h while bash runs + $0.05/active agent-h [Vendor]; MIT | Very new: repo `qaml-ai/run` created 2026-09-23, 33 stars [V] |
| **moo** (heyito) | libkrun microVM per branch/agent, CoW disk, snapshot per git commit | "fork in under a second" [Vendor] | Baked into a "golden image" | Strong: private network stack, port map, own DB/services [V README] | **macOS Apple Silicon only** | Free, MIT | **Alpha**, 40 stars, last push 2026-10-12 [V] |
| **Docker Sandboxes (`sbx`)** | One microVM per sandbox with a private Docker engine. Host-side proxy for egress and credential injection | Not published | Per-sandbox image cache; **no layer sharing between sandboxes** [V] | Strong (own VM + daemon) | macOS, Windows, Linux (Ubuntu 24.04+, KVM) [V] | Local free incl. commercial; cloud metered per second; login required [V] | Shipped Jan 2026, standalone `sbx` later. HN front page Aug 2026 (694 pts) |
| **Devcontainers** | OCI container from `devcontainer.json` | Seconds to minutes (image build/pull) [I] | Image layers + volume mounts | Container network; compose services | Wherever Docker runs | Free spec | Mature, but not agent-specific |
| **E2B** | Firecracker microVM | 717 ms create / 662 ms resume measured [3P]; "few hundred ms" [Vendor] | Templates + FS/memory snapshots | Full VM | Cloud | ~$0.05/vCPU-h + $0.018/GiB-h, per second; paused = free [V] | Mature, 15k stars |
| **Daytona** | Sandboxes (runtime not independently verified) | "sub-90 ms" [Vendor only] | Snapshots / archive | Per sandbox | Cloud | ~$0.0504/vCPU-h, $0.0162/GiB-h [3P] | **OSS repo archived; core went private June 2026** [V] |
| **Modal Sandboxes** | gVisor by default; VM runtime optional [3P] | "sub-second" [Vendor] | FS snapshots → Image; memory snapshots in preview (7-day expiry) [V docs] | Per sandbox | Cloud, GPUs | ~$0.0000394/core-s (≈3× Functions) [3P/V] | Mature |
| **Fly.io Sprites** | KVM micro-VM (Fly Machine) with an inner container; JuiceFS-style object-store root | Create in ~1–2 s; checkpoint/restore is metadata-only [V blog] | 100 GB durable root, checkpoints | Full VM | Cloud | Usage-based, cheap while asleep [V] | Launched Jan 2026 |
| **Vercel Sandbox** | Firecracker microVM | Not published | FS snapshots (30-day default) | VM; up to ~15 ports [3P] | Cloud (iad1) | Active-CPU $0.128/h + memory [V] | GA; 24 h max runtime |
| **Cloudflare Sandboxes** | Containers (VM-backed) + Sandbox SDK | Not published | Backup/restore of workspaces | Per container | Cloud | Active-CPU pricing (~$0.072/vCPU-h [3P]) | GA 2026-04-13 [V] |
| **OpenAI Codex cloud** | Container from `codex-universal` image behind an egress proxy | Cached container state (≤12 h) [V] | Setup + maintenance scripts | Container | Cloud | Bundled with ChatGPT plans | Docs page now labelled "Codex Cloud (Legacy)" [V] |
| **Claude Code on the web** | **Fresh VM per session** (Ubuntu 24.04 x86_64, 4 vCPU / 16 GB / 30 GB); git/secrets go through a proxy [V] | Restored from an FS snapshot of the setup script (cached ~2 days) [V] | Setup script output is snapshotted | VM; Docker, Postgres 16 and Redis 7 preinstalled [V] | Cloud | Pro/Max/Team/Enterprise | GA |
| **Claude Code local sandbox / `sandbox-runtime` (srt)** | Seatbelt (macOS); bubblewrap + netns + socat proxy (Linux/WSL2) | ~process spawn | n/a (host FS) | Network via domain allowlist proxy; **no port/DB isolation** | macOS, Linux, WSL2 | Free, Apache-2.0 | 7.5k stars; active. Anthropic reports 84% fewer permission prompts [V] |
| **Codex CLI sandbox** | Seatbelt at `/usr/bin/sandbox-exec` on macOS [V code] | ~process spawn | n/a | Network on/off | macOS/Linux/Windows | Free | Active |
| **Apple `container` / Containerization** | One lightweight VM per container (Virtualization.framework) | "sub-second" [Vendor]; reviews call startup its weak spot [3P] | OCI images | Per-VM network; container-to-container needs macOS 26 | macOS (Apple Silicon) | Free, Apache-2.0 | 52k stars; 1.0 shipped |
| **Lima v2.x** | Full VM; agent templates; mount-none or project-only mounts; `shell --sync` with confirm-before-writeback | Seconds (VM boot) | Inside VM | Full VM | macOS, Linux, Windows (v2.3) | Free; CNCF incubating | Mature |
| **OrbStack** | Shared Linux VM; fast virtiofs-like FS | Fast | Docker cache | Containers/machines | macOS | $8/user/mo commercial [V] | Mature |
| **microsandbox / smolvm / brood-box** | libkrun microVMs (brood-box uses `clonefile` for workspace CoW) | Sub-second [Vendor] | Images | Full VM | macOS + Linux | Free, Apache-2.0 | 9.4k / 7.3k / 82 stars |
| **Raw CoW clones** (APFS `cp -c`, btrfs/XFS/bcachefs reflink, ZFS clones) | None (just files) | Metadata-bound: vepo's own bench measured ~1 s/agent for a 2k-file tree with `cp -c` | Fully warm | None | APFS, btrfs, XFS(reflink=1), bcachefs, ZFS; **not ext4** | Free | Commodity (used by worktrunk, git-sprout, parhel, riftri) |

---

## 2. Per-tool sections

### 2.1 Dagger `container-use`
- **What it is [V]:** an MCP server/CLI (`cu stdio`). Each agent gets a fresh container plus its own git branch, and you review with `git checkout`. Built on the Dagger engine.
- **Status [V]:** the README carried an archive notice from commit "docs: add archive notice to README" (2026-12-03): *"This project is archived and no longer maintained… We are focusing on making Dagger itself the best build and test environment for agents."* The GitHub `archived` flag was still `false` on 2026-12-10. The last release was v0.4.2 on 2025-08-19.
- **Isolation:** strong container isolation for FS, network, processes, and services. On macOS it runs in Docker's Linux VM, so bind-mount and VM overhead apply [I, consistent with general Docker-on-Mac reports such as the [OrbStack fast-filesystem post](https://orbstack.dev/blog/fast-filesystem)].
- **What users said:** Show HN (82 pts) at launch. The top question was *"what do containers add over and above … worktrees?"*. One user described a "poor man's version" of the same idea: multiple clones plus `docker compose -p`. Long-lived issue #300 is a lock-acquisition failure when forking. Zed shipped an integration ([blog](https://zed.dev/blog/container-use-background-agents)).
- **Implication [I]:** the best-known "container per agent" OSS project is gone. Users will move to Docker Sandboxes (`sbx`), Dagger proper, or DIY setups.

### 2.2 Turso AgentFS
- **Model [V]:** an overlay with the host directory as the read-only base and a SQLite DB as the writable delta. Deletes are whiteouts. The first write to a base file copies the **entire file** into the delta. Every operation is auditable with SQL, and a snapshot is just `cp agent.db`. Mounts via FUSE on Linux and NFS on macOS. `agentfs run` is labelled "experimental sandbox". The README says "This software is in BETA."
- **Gaps:** no port/DB/process isolation, no merge/composition. NFS-on-macOS loopback performance for large `node_modules` trees is unmeasured [I; no benchmark found].
- **Community:** few HN reactions (the FUSE post got 7 pts, 0 comments). Third-party write-ups frame it as complementary to Docker Sandboxes ("what happened" vs "how to run safely").
- **Overlap with vepo:** high conceptually (base + delta, host untouched). vepo's differences are the semantic delta and the native-speed execution path (clonefile/overlayfs rather than NFS/FUSE).

### 2.3 camelFS / camelRun (verified to exist)
- **Who:** camelAI. Repo [`qaml-ai/run`](https://github.com/qaml-ai/run): MIT, created 2026-09-23, 33 stars, described as an *"Open-source runtime for durable AI agents, built entirely on Cloudflare Workers. Claude Managed Agents compatible."*
- **Architecture [Vendor, Dec 8 2026 post]:** inside a container (Cloudflare Containers, Linux 6.18, `CAP_SYS_ADMIN`):
  - a read-only FUSE lower holds the tree manifest in RAM and fetches SHA-256 blobs lazily via a Durable Objects + R2 gateway;
  - a 512 MiB tmpfs is the upper layer;
  - kernel overlayfs combines them. Unprivileged hosts fall back to a single-layer `CowFuse`.
- **Fork and concurrency [Vendor]:** forking (`POST /v2/repos/:id/fork`) copies no files. Concurrent writes from a different lease holder get `409 ref_leased`. Deltas are collected in two phases (`CollectDeltaChunk`/`AckDelta`).
- **Comparison with vepo [I]:** this is the closest architectural cousin to vepo's VFS north star (FUSE lower + overlayfs upper). It is cloud-only and Linux-only, with no semantic merge.

### 2.4 moo (verified to exist)
- [`heyito/moo`](https://github.com/heyito/moo): MIT, created 2026-07-06, **40 stars**, last push 2026-10-12. Tagline: *"Git versions files. moo versions the machine."*
- **Model [V README + install.sh]:**
  - a libkrun microVM per branch/agent (installs `slp/krun/libkrun` and `libkrunfw` via Homebrew) with CoW disk;
  - `moo save` snapshots runtime state tagged to the git commit;
  - a private network stack per machine, with guest ports mapped to stable host ports;
  - "six machines on a 20 GB base cost megabytes and fork in under a second" [Vendor].
- **Limits [V]:** alpha, snapshot format may change, macOS Apple Silicon only (Linux planned), and TCP half-close is not proxied faithfully. `git reset`/`rebase` don't trigger the machine to follow.
- **Adoption:** negligible so far [V star count]. No HN/Reddit discussion found.

### 2.5 Docker Sandboxes (`sbx`) and devcontainers
- **Docker Sandboxes [V docs]:**
  - Each sandbox is a microVM with a private Docker daemon, created with `sbx run claude` / `sbx run codex`.
  - The workspace is mounted via filesystem passthrough (virtiofs) **at the same absolute path as on the host**. A "clone mode" instead mounts the repo read-only and works in a private clone.
  - All egress goes through a host proxy that enforces policy and injects credentials; the real credentials never enter the VM.
  - Each sandbox has its own image cache; images and layers are **not shared** across sandboxes.
  - Linux needs Ubuntu 24.04+ with KVM on bare metal. Local use is free, including commercial use. Cloud sandboxes are billed per second and `sbx move` shifts a sandbox between laptop and cloud.
  - Docker wrote its own VMM for laptops, arguing that Firecracker is cloud-only.
- **User sentiment:**
  - [HN Aug 2026, 694 pts/396 comments](https://news.ycombinator.com/item?id=49239751): strong objection to the **mandatory login** ("Requires login. Garbage."); questions about how it differs from devcontainers; complaints about no custom volume mounts; one user "used Claude to write my own agent sandbox"; also positive reports ("works great").
  - [Rivet reverse-engineered the microVM API](https://rivet.dev/blog/2026-02-04-we-reverse-engineered-docker-sandbox-undocumented-microvm-api/) (HN 90 pts).
  - A recurring argument: *"Is a container breach really the relevant problem for agents?"* Supply-chain attacks and token abuse remain possible inside any sandbox.
- **Devcontainers [I]:** the generic way to get reproducible deps plus compose services per project. Startup is bound by image build/pull. There is no agent-specific orchestration or CoW fork. Both Anthropic and Docker point users to devcontainer-style setups for YOLO mode.

### 2.6 Cloud sandboxes: E2B, Daytona, Modal, Fly Sprites, Vercel, Cloudflare
- **E2B [V docs]:**
  - Firecracker microVMs. Snapshots capture FS and memory; FS-only snapshots cold-boot.
  - Pausing costs ~4 s per GiB of RAM; resume takes ~1 s ([Fly comparison citing E2B docs](https://fly.io/learn/fly-vs-e2b.md)).
  - LogRocket measured 717 ms create / 662 ms resume [3P]. The oft-quoted "~150 ms" is not on E2B's own current docs.
- **Daytona:** sub-90 ms creation is a **vendor-only** claim. The public repo [`daytonaio/daytona`](https://github.com/daytonaio/daytona) is archived: *"As of June 2026, Daytona's core development has moved to a private codebase."* [V].
- **Modal [V docs / 3P]:**
  - gVisor by default. gVisor is a user-space kernel, **not hardware virtualization**.
  - FS snapshots turn into Images. Memory snapshots are in early preview with a 7-day expiry.
  - Sandbox compute costs about 3× Function rates.
- **Fly Sprites [V blog]:**
  - Fly Machines (KVM micro-VMs) with user code in an inner container. 100 GB root on object storage (JuiceFS model), backed by a sparse NVMe cache.
  - Create in ~1–2 s from pre-staged pools. Checkpoint/restore only moves metadata. Sleeps when idle.
  - Simon Willison covered it as both a dev-env and an untrusted-code-API sandbox ([post](https://simonwillison.net/2026/Jan/9/sprites-dev/)). HN comments: "why not docker?"
- **Vercel Sandbox:** Firecracker. Active-CPU billing ($0.128/h). FS snapshots kept 30 days. Max runtime 24 h on Pro. iad1 only [V/3P].
- **Cloudflare Sandboxes:** GA on 2026-04-13 [V changelog]. Active-CPU pricing. Adds backup/restore and FS watch. This is also the substrate camelRun runs on.

### 2.7 OpenAI Codex cloud and Claude Code on the web
- **Codex cloud [V]:**
  - The container uses the `universal` image. A setup script runs with internet; the agent phase has internet **off by default** (limited or unrestricted are options).
  - All traffic goes through an HTTP(S) proxy. Container state is cached for up to 12 h. A maintenance script runs on resume. Secrets are removed before the agent phase.
  - The docs page is now titled "Codex Cloud (Legacy)".
- **Claude Code on the web [V]:**
  - A fresh VM per session: Ubuntu 24.04 x86_64, 4 vCPU / 16 GB RAM / 30 GB disk.
  - A setup script under ~5 min gets an FS snapshot, cached ~2 days. Running processes are not captured.
  - Docker, Postgres 16 and Redis 7 are preinstalled but not running.
  - Idle VMs pause and can be reclaimed.
  - A git proxy swaps a scoped credential for the real token; network secrets are injected by the proxy outside the VM.
  - The underlying hypervisor/runtime (e.g., gVisor or Firecracker) is **not documented**. I found no source.

### 2.8 Claude Code local sandbox (`sandbox-runtime`)
- **Mechanisms [V]:**
  - macOS uses Seatbelt (`sandbox-exec`). Linux/WSL2 uses bubblewrap plus a network namespace, with socat relaying to a host proxy.
  - Writes are limited to cwd, temp, and added dirs. `.git/hooks`, `.claude/settings*` and `.bashrc` stay write-denied.
  - Reads are allowed broadly except credential directories.
  - Only Bash/PowerShell/Monitor commands are sandboxed; Read/Edit/MCP/hooks are not.
- **Known incompatibilities [V]:** `docker`, `watchman`, some Go TLS on macOS, Chromium/rootless Podman on Linux.
- **Escape hatch [V]:** failed commands can be retried with `dangerouslyDisableSandbox`.
- **Open macOS issues [V, sandbox-runtime tracker]:**
  - #596: `/tmp` vs `/private/tmp` canonicalization;
  - #800: Apple `diff` writes to a hardcoded `/tmp`;
  - #419: tty ioctls denied, which breaks TUIs;
  - #844: a denyRead program still runs when named by path;
  - #160: other processes' env/args are readable.
- **Relevance to vepo:** this is the default environment most vepo users will run inside, which matters for nesting (see §3.1).

### 2.9 Local VM options: Apple Containerization, Lima, OrbStack, libkrun tools
- **Apple `container`:** one VM per container. "Sub-second" startup is Apple's claim. Better Stack calls startup the weak point; a DEV review says it is "comparable, not better" [3P]. Container-to-container networking needs macOS 26.
- **Lima v2.0–2.3 [V CNCF/Lima docs]:** explicitly positioned for AI-agent safety:
  - agent templates;
  - recommended mount-none or project-dir-only mounts;
  - `limactl shell --sync` writes changes back only after user confirmation (v2.1);
  - "choose what the agent can see" (v2.3).
  - Lima is CNCF incubating.
- **OrbStack:** fast; $8/user/mo for commercial use.
- **libkrun family:** `microsandbox`, `smolvm` (branchable VMs), and `stacklok/brood-box` (microVMs on macOS/Linux, using `clonefile(2)` for near-instant workspace CoW). Momentum in late 2026 is clearly toward **local microVMs**, and the HN crowd is most excited about microsandbox [3P].

---

## 3. Platform primitives and risks for vepo

### 3.1 Seatbelt / `sandbox-exec`
- **Deprecation [V local]:** `man sandbox-exec` on this machine (macOS 15.0) reads *"sandbox-exec – execute within a sandbox (DEPRECATED)… Developers who wish to sandbox an app should instead adopt the App Sandbox."* Apple DTS says SBPL "has never been documented for third-party use, and thus is not considered API" ([forum](https://developer.apple.com/forums/thread/661939)).
- **Reality:** it still works and it is now load-bearing for the agent ecosystem:
  - Codex CLI hardcodes `/usr/bin/sandbox-exec` [V `codex-rs/sandboxing/src/seatbelt.rs`];
  - Claude Code / srt use it [V];
  - Bazel uses it [3P, 2019].
  - Apple has shipped no replacement for CLI sandboxing [3P]. Removal would break major vendors' products, so near-term removal risk is low [I]. Profile semantics can still drift silently between releases [I].
- **Reliability issues:**
  - path canonicalization (`/tmp` vs `/private/tmp`);
  - tools with hardcoded temp paths;
  - tty ioctl denials;
  - crashes ([FB16964888](https://developer.apple.com/forums/thread/777509)).
- **Nesting is forbidden (key risk for vepo):** a second `sandbox_apply` inside an existing sandbox fails with exit 71. vepo handles this in `crates/vepo-project/src/mac_skeleton.rs` (~L1138–1180):
  - If `VEPO_IN_SANDBOX` is set, it skips Seatbelt entirely.
  - If `sandbox-exec` fails with 71 and `sandbox_apply: Operation not permitted`, it **silently re-runs unsandboxed**.
  - Consequences [V code + I]:
    - (a) inside Claude Code's or Codex's sandbox, which is the common case, vepo's `--readonly` base write-guard is not applied (the outer sandbox's write rules apply instead, and those normally allow writes to cwd, which may include `<base>`);
    - (b) any process can set `VEPO_IN_SANDBOX=1` to opt out of the guard.
  - Recommendation: report the degradation explicitly (a warning, or `--require-sandbox`). Use a non-forgeable signal, for example probing whether `sandbox_check()` reports the process as already sandboxed.

### 3.2 overlayfs in unprivileged user namespaces
- **Upstream [V]:** Linux 5.11 added `FS_USERNS_MOUNT` for overlayfs ([Szeredi pull request](https://lore.kernel.org/lkml/20201217142025.GB1236412@miu.piliscsaba.redhat.com/)). Unprivileged mounters can't write `trusted.*` xattrs, so the `-o userxattr` option was added; it also disables `redirect_dir` and `metacopy`. A later patch warns when trusted-xattr creation fails and suggests `userxattr`.
- **Distros:**
  - Debian 11+ allows unprivileged userns by default [V].
  - **Ubuntu 23.10+/24.04 restricts it with AppArmor** (`kernel.apparmor_restrict_unprivileged_userns=1`). Unconfined processes can create a userns but get **no capabilities** inside it unless an AppArmor profile grants `userns` [V Ubuntu discourse]. Qualys published [three bypasses](https://www.qualys.com/2025/three-bypasses-of-Ubuntu-unprivileged-user-namespace-restrictions.txt).
  - RHEL hardening STIGs require `user.max_user_namespaces=0` unless justified [V].
  - Rootless containers on locked-down hosts fall back to fuse-overlayfs [I].
- **vepo specifics [V code]:** `linux_overlay.rs` runs `unshare -r -m` (non-sudo) then `mount -t overlay … lowerdir=…,upperdir=…,workdir=…` with **no `userxattr`**. Expected outcomes [I — needs a test matrix]:
  - Ubuntu 24.04+ default: mount fails with EPERM.
  - Kernels <5.11 (RHEL 8, older LTS): fails.
  - Hardened RHEL with userns disabled: fails.
  - Other kernels ≥5.11: works, possibly with xattr warnings.
  - Inside Docker containers or CI runners with seccomp default profiles: `unshare` is typically blocked.
- **Implication:** "~3 ms Linux overlay" is accurate on permissive hosts. It needs a documented `sudo` path, an AppArmor profile snippet (like the `bwrap-userns-restrict` profile Ubuntu ships), and a fuse-overlayfs or skeleton fallback.

### 3.3 APFS `clonefile`
- **Directory cloning [V Apple DTS]:** `clonefile()` on a directory is atomic. To be atomic, it **"prevent[s] all changes to the source hierarchy while the operation is in progress"**. In the worst case, a large hierarchy could stall long enough to panic. It is "not slow" per item and the risk grows with hierarchy size and contention. DTS measured 250 files at ~7–9 ms for a directory clone vs ~70 ms for `copyItem` ([thread 784446](https://developer.apple.com/forums/thread/784446)).
- **`cp -c -R` [3P]:** clones per file, so it is syscall-bound on many-file trees. vepo's own reference run measured ~1 s per agent for 2k `node_modules` files.
- **Real `node_modules` data:** no published benchmark found for 50k–100k-file trees. I attempted a local benchmark on a 90k-file `node_modules` but the command was denied in this session, so this is **unmeasured**.
- **vepo specifics [V code]:** `mac_skeleton.rs` calls `clonefile` on whole directories (`node_modules`, `.pnpm`, `dist`, artifact caches). That is fast, but it **locks the source tree** (the user's real `node_modules`) during the clone. A concurrent `pnpm install` or bundler watcher in the main checkout would block [I]. Recommendation: clone from a vepo-owned cache copy, which the code already does on the `cache_nm` path, and benchmark at 100k files.
- **Other caveats:** the clone source and destination must be on the same APFS volume. The dev machine here shows 96% disk used [V `df`]. CoW makes clones cheap, but metadata and inodes still cost [I].
- **Linux equivalents:**
  - reflink on btrfs, XFS (`reflink=1`), bcachefs, and OpenZFS ≥2.2 block cloning;
  - **ext4, the most common Linux FS, does not support it** [3P];
  - worktrunk notes that reflink destinations on btrfs/XFS can lose the exec bit via umask [3P].

### 3.4 FUSE / NFS / FSKit (the VFS north star)
- **Linux:** FUSE needs `/dev/fuse` and `fusermount3`. Writable FUSE is much slower than kernel tmpfs/overlay upper layers (camelAI measured ~9×) [Vendor]. vepo's plan of a read-only FUSE lower plus a kernel overlay upper is the same design camelFS converged on, which is a good sign.
- **macOS:**
  - macFUSE needs a kext or its newer backends.
  - AgentFS chose **NFS loopback** to avoid kexts.
  - **FSKit** (macOS 15.4+) is the sanctioned path. A developer measured 100–150% CPU vs ~40% for the equivalent macFUSE filesystem, and Apple DTS acknowledged the read/write path "current performance is not great" [V forum]. FSKit is also missing byte-range locks and xattrs according to forum reports.
  - Risk for `docs/VFS_ARCHITECTURE.md` [I]: an FSKit backend may be slower than warm skeletons for builds. Scope it to IDE mounts, as the doc already does.

---

## 4. Accuracy check of `docs/COMPARISON.md`

| Claim in COMPARISON.md | Verdict | Notes |
|---|---|---|
| `camelFS / camelRun` exists as "Cloud Agent VFS (FUSE + OverlayFS)" | **Accurate** | Verified: camelAI, `qaml-ai/run`, MIT. Add a link; it is obscure (33 stars). "Git-Native Export: Yes" is **unverified**: camelFS uses its own CAS lineage/refs and I found no git export. "Milliseconds" spawn holds for the fork; container cold start is not ms. |
| `moo` = "Local CoW MicroVMs… sub-second fork… Apple Silicon HVF" | **Accurate but needs caveats** | Verified exists (libkrun/HVF). Add **alpha, 40 stars, macOS-only**. "Sub-second" is vendor-only. "Heavy image management" fits its golden-image flow. |
| Dagger `container-use`: "Seconds… Strong isolation… Yes (Git branches)" | **Outdated** | Characterization is fine, but the project was **archived 2026-12-03**. Mark it archived or replace it with Docker Sandboxes. |
| Turso AgentFS: "Milliseconds; FS Sandbox; no port/DB isolation; Manual export" | **Mostly accurate** | Add **BETA**, FUSE (Linux)/NFS (macOS), and whole-file copy-up on first write. "Low (SQLite/CoW upper)" is correct per Turso docs. |
| E2B/Sprites/Modal/Daytona: "~150 ms–2 s (snapshot resume)" | **Roughly OK** | Independent: E2B 717 ms create / 662 ms resume; Sprites ~1–2 s create. 150 ms is not documented by E2B today. |
| "**Strongest** (Firecracker / gVisor **hardware isolation**)" | **Inaccurate wording** | gVisor (Modal's default) is a user-space kernel, not hardware isolation. Daytona's runtime isn't publicly documented as a microVM. Say "VM or gVisor isolation". |
| Grouping Daytona with E2B/Sprites/Modal as OSS-ish infra | **Update** | Daytona's OSS repo was archived in June 2026; core is now private. |
| "Raw CoW Clones: 1–10 s (metadata-bound)… no ext4 support" | **Accurate** | Matches vepo's bench and reflink FS support lists. Also mention XFS/bcachefs/ZFS block cloning. |
| "Riftri / Parhel: CoW-backed worktrees" | **Accurate (exist)** | `assistant-ui/riftri` (35★) and `myrk-kale/parhel` (12★); both tiny. |
| vepo "Partial–Strong (Seatbelt `--readonly`…)" | **Overstated in common deployments** | When run inside Claude Code or Codex sandboxes, Seatbelt nesting fails and vepo silently runs unsandboxed (§3.1). |
| vepo "~3 ms (Linux overlay)" | **Conditional** | Only where unprivileged userns can mount overlay (kernel ≥5.11, not Ubuntu 24.04 default, not hardened RHEL, not most containers). |
| "Execution-layer tools … E2B/Sprites/Modal" list | **Incomplete** | Missing: **Docker Sandboxes (`sbx`)** (the 2026 mindshare leader), **Claude Code `sandbox-runtime`** (same Seatbelt/bwrap primitives as vepo), Codex CLI sandbox, Apple `container`, Lima v2 agent mode, microsandbox/smolvm/brood-box, Vercel/Cloudflare Sandboxes, Claude Code on the web / Codex cloud. |
| "Where alternatives beat vepo: full stateful service stacks → `moo` or container-use" | **Directionally right** | Better examples now: Docker Sandboxes (private Docker engine per VM) and Claude Code on the web (Postgres/Redis/Docker preinstalled per VM). |

---

## 5. What this means for vepo

1. **The isolation layer is commoditizing fast.**
   - Docker (`sbx`, free locally), Apple (`container`), Lima (agent mode), libkrun projects, and every cloud agent product (Claude Code web, Codex cloud) now give a VM or microVM per agent with ports, DBs and services handled.
   - vepo's Seatbelt write-guard and port offsets are **weaker isolation** than any of these.
   - vepo cannot win on isolation strength. It should position on **speed of the inner loop (ms vs s), warm caches without per-sandbox image duplication, and semantic deltas**. Docker Sandboxes explicitly does not share image layers between sandboxes, and moo needs golden images.
2. **Be a layer, not a rival.** The most credible story is "vepo inside your sandbox":
   - run under Claude Code's srt or Codex Seatbelt, inside `sbx` / Lima / Claude Code web VMs, or as the workspace provider for orchestrators.
   - This requires fixing nested-sandbox behaviour (explicit warning or an outer-sandbox-aware profile) and testing `linux-overlay` inside containers and VMs where `unshare` may be blocked.
3. **Fix the honesty gaps in COMPARISON.md:**
   - mark container-use as archived;
   - mark moo as alpha/macOS-only;
   - mark AgentFS as beta;
   - change the gVisor "hardware isolation" wording;
   - add Docker Sandboxes and sandbox-runtime;
   - caveat the "~3 ms overlay" and "Seatbelt" rows with their preconditions.
   - Reviewers will check these things; this report found each problem with one search.
4. **Linux portability is the biggest technical risk.** Ubuntu 24.04+ AppArmor userns restrictions, missing `userxattr`, ext4 (no reflink), and container-hosted CI all hit `linux-overlay` in its non-sudo mode. Add:
   - a capability probe (`vepo doctor`);
   - an AppArmor profile;
   - a fuse-overlayfs fallback.
5. **macOS risks are manageable but real:**
   - Seatbelt is deprecated-but-entrenched, so low removal risk, but keep profiles minimal and tested on each macOS major release.
   - Directory `clonefile` locks the source tree, so always clone from vepo-owned caches.
   - FSKit performance is currently poor, so don't bet IDE mounts on it for build-heavy paths yet.
6. **Watch list:**
   - camelFS: the same FUSE-lower/overlay-upper design, cloud-hosted, with leases/409 semantics close to vepo's leases.
   - moo: if it gains traction, "machine state per commit" is a feature vepo lacks.
   - Docker Sandboxes clone mode: read-only source plus a private clone is basically a coarse-grained vepo slot.
   - Lima `--sync` with confirmed write-back.

---

## 6. Gaps / not verified
- No published APFS `clonefile` benchmark on 50k–100k-file `node_modules`. My local attempt was denied, so run `cp -c -R` vs directory `clonefile` on a real tree.
- Underlying sandbox runtime of Claude Code on the web and Codex cloud: not documented publicly.
- Docker Sandboxes startup latency: not published.
- Daytona isolation technology: not independently verified.
- vepo's overlay behaviour on Ubuntu 24.04 / RHEL 9 / inside Docker: inferred from documented kernel and distro policy, not tested.
- No Reddit threads specific to camelFS, moo, or AgentFS were found; HN discussion of them is minimal.

---

## Sources
- container-use: https://github.com/dagger/container-use (README archive notice, commit 2026-12-03) · https://news.ycombinator.com/item?id=44193933 · https://github.com/dagger/container-use/issues/300 · https://zed.dev/blog/container-use-background-agents · https://dagger.io/blog/agent-container-use
- AgentFS: https://github.com/tursodatabase/agentfs · https://docs.turso.tech/agentfs/guides/overlay · https://turso.tech/blog/agentfs-overlay · https://turso.tech/blog/agentfs-fuse · https://news.ycombinator.com/item?id=46218308
- camelFS/camelRun: https://github.com/qaml-ai/run · https://camelai.com/blog/mount-live-versioned-filesystem-into-ai-agent-vms-fuse · https://camelai.com/blog/how-to-build-an-ai-agent-swarm · https://camelai.com/docs/camelrun/multi-agent
- moo: https://github.com/heyito/moo (README, scripts/install.sh)
- Docker Sandboxes: https://docs.docker.com/ai/sandboxes/ · https://docs.docker.com/ai/sandboxes/architecture/ · https://docs.docker.com/ai/sandboxes/install/ · https://www.docker.com/blog/why-microvms-the-architecture-behind-docker-sandboxes/ · https://news.ycombinator.com/item?id=49239751 · https://news.ycombinator.com/item?id=48223693 · https://rivet.dev/blog/2026-02-04-we-reverse-engineered-docker-sandbox-undocumented-microvm-api/
- E2B: https://e2b.dev/docs/billing · https://docs.e2b.dev/sandbox/snapshots · https://docs.e2b.dev/sandbox/persistence · https://blog.logrocket.com/comparing-ai-agent-sandbox-platforms-e2b-modal-daytona-and-more/ · https://fly.io/learn/fly-vs-e2b.md
- Daytona: https://github.com/daytonaio/daytona (archive notice) · https://www.daytona.io/pricing · https://www.agent37.com/blog/daytona-sandbox
- Modal: https://modal.com/docs/guide/sandbox-snapshots · https://modal.com/docs/guide/sandbox-memory-snapshots · https://modal.com/pricing · https://www.beam.cloud/blog/e2b-vs-modal
- Fly Sprites: https://fly.io/blog/design-and-implementation/ · https://fly.io/sprites/checkpoint-restore/ · https://simonwillison.net/2026/Jan/9/sprites-dev/ · https://news.ycombinator.com/item?id=46561089
- Vercel / Cloudflare: https://vercel.com/docs/vercel-sandbox/pricing · https://vercel.com/changelog/vercel-sandbox-can-now-run-for-up-to-24-hours · https://developers.cloudflare.com/changelog/2026-04-13-containers-sandbox-ga · https://blog.cloudflare.com/sandbox-ga · https://upstash.com/blog/ai-sandbox-pricing-active-cpu-vs-wall-clock
- Codex: https://learn.chatgpt.com/docs/environments/cloud-environment · https://developers.openai.com/codex/cloud/agent-internet · https://github.com/openai/codex/blob/main/codex-rs/sandboxing/src/seatbelt.rs
- Claude Code: https://code.claude.com/docs/en/sandboxing · https://code.claude.com/docs/en/cloud-environments · https://www.anthropic.com/engineering/claude-code-sandboxing · https://github.com/anthropics/sandbox-runtime (issues #160, #419, #596, #800, #844)
- Apple / Lima / OrbStack / libkrun: https://github.com/apple/container · https://github.com/apple/containerization · https://betterstack.com/community/guides/tools/apple-container-machines/ · https://lima-vm.io/docs/examples/ai/ · https://www.cncf.io/blog/2025/12/11/lima-v2-0-new-features-for-secure-ai-workflows/ · https://www.cncf.io/blog/2026/03/25/lima-v2-1-macos-guests-and-enhanced-ai-agent-safety/ · https://cncf.io/blog/2026/11/08/lima-v2-3-native-on-windows-vmnet-on-linux-and-menu-tui · https://docs.orbstack.dev/licensing · https://github.com/superradcompany/microsandbox · https://github.com/smol-machines/smolvm · https://github.com/stacklok/brood-box
- Seatbelt: local `man sandbox-exec` (macOS 15.0) · https://developer.apple.com/forums/thread/661939 · https://developer.apple.com/forums/thread/777509 · https://jmmv.dev/2019/11/macos-sandbox-exec.html · https://gastown.dev/docs/research/macos-sandbox-exec · https://news.ycombinator.com/item?id=31973232
- overlayfs/userns: https://lore.kernel.org/lkml/20201217142025.GB1236412@miu.piliscsaba.redhat.com/ · https://lkml.iu.edu/2012.0/08266.html · https://lkml.indiana.edu/hypermail/linux/kernel/2202.0/02759.html · https://discourse.ubuntu.com/t/understanding-apparmor-user-namespace-restriction/58007 · https://www.qualys.com/2025/three-bypasses-of-Ubuntu-unprivileged-user-namespace-restrictions.txt · https://metadata-backend.ftp-master.debian.org/changelogs/main/b/bubblewrap/stable_README.Debian · https://www.stigviewer.com/stigs/red_hat_enterprise_linux_9/2026-02-05/finding/V-257816
- clonefile/reflink: https://developer.apple.com/forums/thread/784446 · https://developer.apple.com/forums/thread/818372 · https://docs.rs/crate/worktrunk/0.60.0/source/src/copy.rs · https://docs.rs/crate/git-sprout/0.1.1 · https://ma.ttias.be/deduplicating-git-worktrees-ext4-jdupes/
- FSKit: https://developer.apple.com/forums/thread/831338 · https://forum.rclone.org/t/macos-rclone-mount-with-fuse-t-via-fskit/53608
- Riftri/Parhel: https://github.com/assistant-ui/riftri · https://github.com/myrk-kale/parhel
