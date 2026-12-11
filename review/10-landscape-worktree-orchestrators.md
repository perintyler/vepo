# 10: Landscape of worktree tools and agent orchestrators

*Research date: 2026-12-10. Scope: git-worktree managers, CoW worktree tools, and parallel-agent orchestrators (GUI/TUI/CLI), compared with vepo.*

**Method and confidence.**
- Star counts, licenses, last push and latest release come from the GitHub API (`gh api`), pulled 2026-12-10. They are verified.
- Product behavior comes from each project's own README or docs, which are primary sources. Claims stated only in marketing are marked as such.
- User sentiment comes from Hacker News threads, GitHub issues, Cursor/Grok forum threads and blogs.
- **Reddit and X/Twitter were not reachable.** My search and fetch tools are blocked on reddit.com, and X needs a login. **This file has no Reddit or X quotes.** If those voices matter, someone should collect them by hand.
- Text marked *(inference)* is my reading, not something a source says.

---

## 0. TL;DR: five facts that change the picture since docs/COMPARISON.md was written

1. **Consolidation and churn.**
   - **Conductor is joining Meta.** Conductor Cloud shut down in November 2026. Per HN quotes of the announcement, new signups closed Nov 4. The local app is "winding down in early 2027", though the current announcement page now says "Plans have changed! We'll still be developing Conductor."
   - **Vibe Kanban is sunsetting.** Bloop shut down on 2026-04-10, and the project is now community-maintained.
   - **Crystal was deprecated** in Feb 2026 and replaced by Nimbalyst.
   - **Superset was renamed Paradev** on 2026-10-26, alongside an $11.5M seed. It is now MIT.
   - **Cursor is now "Grok Build"** after SpaceX/xAI acquired Anysphere. The rename happened ~2026-11-30, and Cursor's docs URLs redirect to docs.grok.com.
   - **coderabbitai/git-worktree-runner is archived** (last release v3.1.0, 2026-11-17).
2. **The largest projects now are runtimes and control planes with worktrees built in, not worktree tools.**
   - Orca has **173k★**, T3 Code **96k★**, Herdr **55k★**, cmux **29k★**, Vibe Kanban **29k★** and Paseo **28k★**.
   - These dwarf the pure worktree managers: Worktrunk 13k★, workmux 3.1k★, gtr 1.8k★, gwq 0.5k★.
   - The battle is over the agent UI (mobile, remote, notifications, review), not over isolation. For all of them, isolation is a commodity `git worktree add`.
3. **Copy-on-write dependency sharing is already shipping in mainstream tools.** It is no longer only in niche CoW tools.
   - **Worktrunk** has `wt step copy-ignored`, which reflinks `target/`, `node_modules`, etc. on APFS, btrfs, XFS and ReFS. Worktrunk also has a `hash_port` template filter for per-worktree dev-server ports.
   - **Orca** "Shared Paths" uses an APFS clone-copy, falling back to a symlink.
   - **Parhel**, **Riftri** and **Rift (anomalyco, the OpenCode org, 1.4k★)** are dedicated CoW worktree tools.
   - COMPARISON.md lists Worktrunk's dependency handling as "Hook-dependent". **That is out of date.**
4. **Riftri and Parhel both exist**, but they are tiny: 35★ and 12★.
   - **Riftri:** `assistant-ui/riftri`, MIT, created 2026-09.
   - **Parhel:** `myrk-kale/parhel`, MIT, created 2026-10-22, last push 2026-10-25.
   - COMPARISON.md skips the more important sibling, **Rift** (`anomalyco/rift`). Rift ships as an OpenCode V2 worktree backend.
5. **The universal unsolved problems are not file isolation.** The same complaints recur across every tool and thread:
   - review burden
   - shared DB/services/ports
   - setup scripts that silently don't run
   - stale or leaked worktrees eating disk
   - hooks and config leaking between worktrees
   - merge conflicts deferred to the end

   Orchestrators answer these with conventions such as setup scripts, `$CONDUCTOR_PORT`, `.worktreeinclude` and auto-cleanup caps. None of them changes the substrate.

---

## 1. Summary table

| Tool | Kind / UX | Isolation | Deps (node_modules / venv / target) | Ports / DB / env | Merge back | Platforms | License / price | Adoption (2026-12-10) | Status |
|---|---|---|---|---|---|---|---|---|---|
| `git worktree` (plain) | CLI primitive | Linked worktree, shared `.git` | None (tracked files only) | None | Normal git merge/rebase | All | GPL (git) | Universal | Stable; man page still says multi-checkout is "experimental", submodules "incomplete" |
| **Worktrunk** (`wt`) | CLI (Rust) + agent plugins | git worktree | **Reflink copy of ignored files** (`copy-ignored`) + hooks | `hash_port` filter; hooks | `wt merge` (squash/rebase/ff + remove), LLM commit msgs | macOS/Linux/Windows (`git-wt`) | MIT/Apache-2.0, free | 13.0k★, v0.84.0 (2026-12-08) | Very active |
| **Conductor** | macOS GUI | git worktree per workspace | Setup script + "Files to copy" | **Per-workspace port range, `$CONDUCTOR_PORT`** | Diff viewer → PR → merge → archive | macOS only | Closed, free | YC; high mindshare | **Joining Meta**; Cloud shut down Nov 2026; local future unclear |
| **Paradev (ex-Superset)** | Electron desktop + CLI/SDK/MCP + mobile | git worktree | Setup/teardown scripts | Shows ports; **does not assign** ranges | Diff viewer, commit/push/PR/merge in-app | macOS (Linux AppImage experimental; no Windows) | MIT (since Nov 2026, was ELv2); Free + Pro/Team | 17.4k★, daily canary | Very active, $11.5M seed |
| **Claude Code native** | CLI flag/tool, desktop, subagents | git worktree under `.claude/worktrees/` (or `WorktreeCreate` hook) | `.worktreeinclude` (copies ignored files); deps are user's job | None | User's job (or `/batch` PRs) | All | Proprietary | Built-in | Rapid iteration; many worktree bugs filed |
| **OpenAI Codex app/CLI** | Desktop app + CLI (`--worktree` since ~Oct 2026) | git worktree in `$CODEX_HOME/worktrees`, **detached HEAD** | "Local environments" setup scripts; `.worktreeinclude` | None | **Handoff** between Local and worktree; snapshot before delete | macOS/Windows/Linux | Apache-2.0 CLI (138k★) | Built-in | Active; many worktree bugs, esp. Windows/WSL |
| **Cursor → Grok Build** parallel agents | IDE / Agents Window | git worktree (+ cloud background agents) | `.cursor/worktrees.json` setup commands; **advises against symlinking deps** | None | `/apply-worktree`, PR from Agents Window; best-of-n compares only | macOS/Windows/Linux | Proprietary, paid | Huge user base | Rebranded; forum full of setup-not-running bugs |
| **Vibe Kanban** | Web UI (npx), kanban | git worktree per task attempt | Setup scripts | Dev server per workspace | PRs w/ AI descriptions | Cross-platform (Rust+Node) | Apache-2.0 | 29.0k★ | **Sunsetting**; community-maintained |
| **claude-squad** (`cs`) | Go TUI over tmux | git worktree | None built-in | None | Commit/push branch | macOS/Linux | AGPL-3.0 | 9.0k★, v1.0.20 (2026-08) | Slow maintenance ("abandoned?" issue #250) |
| **ccmanager** | Node TUI (no tmux) | git worktree; devcontainer integration | `.worktreeinclude`; copies Claude session data | None | Merge helpers | Cross-platform | MIT | 1.3k★, v4.4.11 (2026-10) | Active |
| **Crystal → Nimbalyst** | Electron desktop | git worktree (opt-in in Nimbalyst) | n/a | n/a | Squash/rebase to main | macOS/Linux/Win | MIT core; Teams pricing TBD | Crystal 3.1k★ (archived in practice) | Crystal deprecated Feb 2026 |
| **Sculptor** (Imbue) | Desktop app | **Now git worktree by default** (Docker container backend now "experimental"); also clone/in-place/jj modes | devcontainer (container mode) | n/a | Merge review / PR | Mac (Apple Silicon), Linux | MIT, free | 290★, v0.50.0 (2026-11) | Research preview |
| **uzi** | Go CLI + tmux | git worktree | `devCommand` | **`portRange` + `$PORT`** | checkpoint/merge | macOS/Linux | MIT | 582★; last push 2025-06 | **Dormant** |
| **gwq** | Go CLI + fuzzy finder | git worktree | `copy_files`, `setup_commands` | None | n/a | macOS/Linux | Apache-2.0 | 485★ | Active-ish |
| **git-worktree-runner** (`gtr`) | Bash CLI | git worktree | Config copy + install hooks | None | `gtr clean --merged` | macOS/Linux/Win | Apache-2.0 | 1.8k★ | **Archived** (Nov 2026) |
| **workmux** | Rust CLI, tmux/Zellij | git worktree | Copy files, **symlink deps**, post-create hooks | Hooks | Merge + cleanup | macOS/Linux | MIT | 3.1k★, v0.1.286 | Very active |
| **Orca** (stablyai) | Desktop + CLI + mobile + remote server | git worktree; SSH/WSL/remote; (README: "give a worktree its own cloud VM") | `.worktreeinclude`; `sharedDirectories` symlink; **APFS clone-copy shared paths** | n/a | Commit/PR/checks in-app | macOS/Windows/Linux | MIT | **173k★** | Very active (new 2026 leader) |
| **T3 Code** | Desktop/web/mobile control plane | Optional worktree per thread | n/a | n/a (secondary source: ports/DB not isolated) | Diff → commit/push/PR | macOS/Win/Linux | MIT | **96k★** | Very active |
| **Herdr** | Terminal runtime/multiplexer | None itself (owns terminals); user picks isolation | n/a | n/a | n/a | macOS/Linux/Win beta | Apache-2.0 | **55k★** | Very active |
| **Paseo** | Daemon + desktop/mobile/web/CLI | git worktree per agent | n/a | n/a | Diffs, PRs | All + Docker | Custom ("NOASSERTION") | 27.8k★ | Active |
| **Emdash** | Desktop | git worktree, local or **SSH** | n/a | n/a | Diff/PR | macOS/Windows/Linux | Apache-2.0 | 6.4k★ | Active ("Classic" + new) |
| **cmux** (manaflow) | Ghostty-based terminal | None (terminal only; shows branch/ports per tab) | n/a | Shows listening ports | n/a | macOS | GPL | 29.2k★ | Active |
| **Intent** (Augment) | macOS desktop, spec-driven | worktree per "Space" | n/a | n/a | In-app PR/merge | macOS (Windows waitlist) | Proprietary; Context Engine needs paid plan | Public beta | Vendor claims only |
| **Dagger container-use** | MCP server | Container + git branch | Container layers | **Full (container network)** | git branches | Linux/macOS (Docker) | Apache-2.0 | 4.1k★, v0.4.2 (2025-08) | Stale releases |
| **Riftri** | Rust CLI | Real linked worktree over an **immutable CoW base** (APFS clone / btrfs/XFS reflink / OverlayFS / ReFS) | Not documented for ignored dirs | None | Doesn't manage merges | macOS/Linux/Windows(ReFS) | MIT | **35★**, no releases | Pre-1.0, very new |
| **Parhel** | Rust git extension (`git parhel add`) | Real worktree + **CoW clone of whole working tree incl. ignored** | **Yes**: `node_modules`, `target/`, `.venv` come along (0.5 s vs 6.9 s; ~8 MiB vs 383 MiB, self-reported) | None | Plain git | macOS APFS; Linux btrfs/XFS (ext4 via "store") | MIT | **12★**, v0.4.1 (2026-10-24) | Brand new |
| **Rift** (anomalyco) | CLI + OpenCode V2 plugin | **CoW snapshot of whole workspace** (btrfs subvol / reflink / APFS clonefile), detached HEAD, *not* a linked worktree | Filtered copy omits `node_modules`/`target`/venvs by default; `--copy-all` keeps them; postcreate hooks | Hooks get `RIFT_ID` (e.g. `docker compose -p rift-$RIFT_ID`) | Plain git | Linux x64, macOS; Windows unsupported | No license file | 1.4k★, v0.0.13 | "Early software" |

---

## 2. Plain `git worktree`

**Facts (git-scm.com/docs/git-worktree):**
- **Shared vs per-worktree state.** A new worktree shares "everything except per-worktree files such as `HEAD`, `index`". All `refs/` are shared. Config is shared unless `extensions.worktreeConfig` is on.
- **Same branch twice is refused.** "By default, `add` refuses to create a new worktree when <commit-ish> is a branch name and is already checked out by another worktree"; `--force` overrides it. Codex documents the user-facing error: `fatal: 'feature/a' is already used by worktree at '<path>'`.
- **The BUGS section:** "Multiple checkout in general is still experimental, and the support for submodules is incomplete. It is NOT recommended to make multiple checkouts of a superproject."
- **Untracked and ignored files** (`.env`, `node_modules`, `.venv`, `target/`, local SQLite) are absent from new worktrees. Every orchestrator re-solves this with `.worktreeinclude`, setup scripts or CoW copies.
- **Hooks and config are shared.** Hooks and `core.hooksPath` live in the shared config, so tools that touch them leak across worktrees. Claude Code issues #27474 and #88747 are about exactly this.
- **Cleanup.** Manually deleted worktrees leave admin entries until `git worktree prune` or `gc.worktreePruneExpire`. Branches checked out in stale worktrees can't be deleted (Claude Code #26725).

**What users say:**
- "Git worktrees are global mutable state; all containers on your laptop are contending on the same git database." (CBLT, HN 45489884)
- Worktrees make checkouts easy, "but you're still constrained by the same local dev setup (DB, services, ports)… Spinning up multiple local full stacks also hits resource limits pretty quickly." (roniman, Ask HN 46510462)
- "multiple worktrees are one of the most-overlooked useful Git features" (Hackbraten, HN 46765489).
- Blogs repeat the same disk numbers:
  - 200 MB–1 GB of `node_modules` per worktree.
  - One Mac had 307 `node_modules` folders totalling 67.4 GB.
  - Augment's guide lists overwrites, stale views and `.git/index.lock` contention beyond 3–4 agents.

---

## 3. Worktrunk (`wt`), max-sixty/worktrunk

**Facts (README, worktrunk.dev, GitHub API):**
- **Project.** Rust CLI by Max Sixty (PRQL/Xarray maintainer). MIT OR Apache-2.0. 13.0k★. Created 2025-10-17. **84 minor releases in ~14 months**, latest v0.84.0 on 2026-12-08. The README claims it "has quickly become the most popular git worktree manager" (self-claim).
- **Core commands.** `wt switch [-c] [-x claude] <branch>` (create + launch agent), `wt list` (status of all worktrees), `wt remove`, and `wt merge` (squash/rebase, fast-forward target, remove the worktree).
- **Hooks.** `pre-start`, `post-start`, pre-merge and post-merge hooks. Templated and branch-scoped vars.
- **`wt step copy-ignored`** reflinks gitignored files from the primary worktree.
  - Filesystems: APFS, btrfs, XFS and ReFS. Full copy on ext4/NTFS; `reflink-only = true` skips files that can't be reflinked.
  - Example from the docs: 14 GB `target/` in ~20 s, vs 2 min and 14 GB for `cp -R`. First Rust build drops from ~68 s to ~3 s.
  - Caveats in the docs: Python venvs "contain absolute paths and can't be copied" (use `uv sync`). For Node, symlinking `node_modules` is suggested when there are no native deps.
- **Other features.** `hash_port` template filter gives each worktree a stable unique dev-server port. LLM commit messages. `wt step prune` removes integrated worktrees. `wt step tether` kills a process tree when its worktree is removed. Agent plugins for Claude Code, Codex, OpenCode and Gemini.
- **Platforms.** macOS, Linux and Windows. On Windows it installs as `git-wt` because Windows Terminal owns `wt`.

**Strengths:**
- The best CLI UX in this category. Worktrees are addressed by branch name, there's one command to create and launch an agent, and merge plus cleanup is one step.
- Already covers the two things COMPARISON.md credits only to vepo, at the worktree level: warm deps via CoW, and port separation.
- Extremely active maintainer.

**Weaknesses and complaints:**
- Still physical worktrees with line-based merges.
- Venvs can't be CoW-copied.
- Reflink is per-file, so time scales with file count. That hurts huge `node_modules` *(inference from the docs' "time scales with file count")*.
- Top open issue is Jujutsu (jj) support (#926, 14 comments). Users want it beyond git.
- No substantive HN discussion found; the Show HN got 1 point. Adoption appears to have come via X and word of mouth. The author's launch post is on X, which I couldn't fetch.

---

## 4. Conductor (conductor.build, Melty Labs, YC)

**Facts (docs / llms-full.txt, YC launch, HN):**
- **What it is.** Closed-source macOS app, launched July 2025. Free, using your existing Claude Code/Codex login.
- **Isolation.** Each workspace gets its own "branch, git worktree, run environment, and shared context folder." The docs say workspaces "isolate development state, not system permissions"; agents run unsandboxed as your user.
- **Setup.** A setup script runs on workspace creation. "Files to copy" handles static gitignored files. New workspaces contain only tracked files.
- **Ports.** "Conductor gives each workspace its own port range"; use `$CONDUCTOR_PORT` (e.g. `pnpm dev --port $CONDUCTOR_PORT`). This is one of the few tools that allocates ports itself.
- **Agents.** Bundles its own Claude Code, Codex and Muse Code builds ("Do not update or modify them"). Also supports Cursor, OpenCode and Antigravity.
- **Review flow.** Diff viewer, then Checks tab, then PR, merge and archive.
- **Corporate status.** **Conductor is joining Meta** (HN 50369503, 222 pts / 228 comments).
  - Per commenters quoting the announcement: new signups closed Nov 4, Conductor Cloud went read-only Nov 13 and shut down Nov 20, and local Conductor "will start winding down in early 2027".
  - The announcement page as fetched today instead says: "Plans have changed! We'll still be developing Conductor", that Cloud "will shut down over the next few weeks", and "We'll have something new for you to use early next year." It offers Settings → Export data. **Treat the local app's future as uncertain.**

**What users say:**
- "took 90% of the friction out of working with and using worktrees" (adam-eclse, HN 50369503).
- "doesn't work so well if you want to work across multiple repositories" (dewey).
- On the move to VMs: "Conductor Cloud actually eliminated worktrees by giving each workspace its own VM"; T3 parallel agents "still share a machine and need worktrees for isolation" (dregitsky, boxes.dev founder, so a biased source).
- Users report migrating to T3 Code, Paseo, Orca, Herdr, Paradev (which imports Conductor worktrees), boxes.dev, or plain Claude Code with "one git worktree per session".
- simonw was trying Conductor and noted that setup needs "a script that installs the dependencies etc before the container starts," which is not obvious (HN 45489884).
- Blog caveats (madewithlove, morphllm):
  - "four parallel agents potentially mean four times as many bugs to catch"
  - "on Claude Pro, this means hitting rate limits within minutes"

---

## 5. Paradev (formerly Superset), ParadevAI/Paradev (superset-sh/superset redirects)

**Facts (README, GitHub API, press):**
- **Rename and licensing.** Renamed 2026-10-26 with an $11.5M seed led by USV. The `superset` CLI alias still works. 17.4k★. MIT since ~Nov 2026; earlier releases were Elastic License 2.0.
- **Isolation.** A worktree plus branch plus terminal per agent. The README is explicit: "Worktrees do not sandbox processes."
- **Setup.** Setup and teardown scripts, with `SUPERSET_WORKSPACE_PATH` available to them.
- **Ports.** Shows the ports each workspace listens on, but: "Paradev does not assign port ranges, so set per-workspace config in a setup script."
- **Review and agents.** Diff viewer with line-level feedback to the agent, commit/push/PR/merge in-app. Many agents supported, BYO subscriptions. CLI, TypeScript SDK and MCP server, plus an "orchestrate" skill.
- **Platforms.** macOS; experimental Linux AppImage; **no Windows**. iOS and Android companions.
- **Pricing.** Free (local) / Pro (remote, automations, mobile, Linear/Slack) / Team and Ultra (cloud workspaces).

**What users say (Show HN 46368739):**
- Praise:
  - "I've used superset at work this last week, and it's great!" (roggenbuck)
  - Worktrees are quick enough to open for "any small tasks" (hoakiet98).
- Against worktrees:
  - "I really think git worktrees are a bad approach" (eigenvalue, who prefers shared state plus agent messaging).
  - Most tools don't simplify "Git merges or conflicts to main" (sathish316).
- State and ports:
  - "this means I would need ten different copies of my database" (101008).
  - jpalomaki wished the tool would "manage the ports".
- Resources: "10 parallel rust builds would kill my computer" (Leynos).
- Review and value:
  - "Doesn't human review time become a bottleneck?" (thorum)
  - "10x the cost with 0 to show" (nickphx)
- Top GitHub issues: Linux support (#405), SSH/remote use (#1513), "Make login non-required" (#2685), multi-repo projects (#2364), and input-lag performance regressions.

---

## 6. Claude Code native worktrees

**Facts (code.claude.com/docs/en/worktrees):**
- **Creating worktrees.** `claude --worktree <name>` / `-w` creates `.claude/worktrees/<name>/` on branch `worktree-<name>`. `--worktree "#1234"` (or a PR/MR URL) fetches a pull request. Claude can also move itself with the `EnterWorktree`/`ExitWorktree` tools.
- **Subagent isolation.** `isolation: worktree` in custom subagent frontmatter, or "use worktrees for your agents". Clean subagent worktrees are removed immediately; dirty ones wait for a periodic sweep (`cleanupPeriodDays`).
- **Base branch.** `worktree.baseRef` is `"fresh"` (remote default branch, the default) or `"head"`. Arbitrary branch names are not allowed.
- **Ignored files.** `.worktreeinclude` (gitignore syntax) copies ignored files like `.env`. **No dependency handling:** "ask Claude to install dependencies, or run your project's setup yourself".
- **Isolation is enforced by tool-call checks:**
  - blocks edits and commands targeting the main checkout
  - blocks git redirects (`-C`, `GIT_DIR`, ...)
  - blocks unparseable command shapes

  The docs admit the gap: "a command that writes into the main checkout without running git there, such as `cp` or a shell redirect, isn't refused."
- **Non-git VCS.** `WorktreeCreate`/`WorktreeRemove` hooks replace git entirely. **This is a direct integration point for vepo.** A `WorktreeCreate` hook could return a vepo checkout path *(inference; the hook contract is "print the directory path")*.
- **Known gotchas documented in the page itself:**
  - Gitignored files don't count as work, so "you can lose them at exit".
  - LFS pointer files remain when LFS is installed `--local` (filter drivers are skipped for security).
  - Reusing a name can overwrite the `worktree-<name>` branch without checking for unmerged commits.
  - Locks are left behind by `-p` runs.

**What users say (GitHub issues, anthropics/claude-code):**
- **#12513**, "Option to disable automatic worktree creation for solo developers" (47 comments, closed). The desktop app was forcing worktrees: "Solo developers forced into multi-branch workflow they don't need." #21236 (32 comments) asks the same for linked repos.
- **#26725**, "Stale worktrees are never cleaned up" (17 comments, open). Leftover full repo copies, and branches that "cannot be deleted even with `git branch -D`."
- **#34437**, "Worktrees should share the same project directory as the main repo" (23 comments, open). Memory, history and settings are fragmented per worktree path. #52113 is similar: sessions keyed by cwd, can't move a running session into a worktree, `/worktree` requires a git repo.
- **#27474 / #88747** (19 and 21 comments). Worktree creation rewrites `core.hooksPath`, so "worktrees run the MAIN checkout's hooks."
- **#33045** (21 comments). `isolation: "worktree"` "has no effect for team agents — agent runs in main repo."
- **#36182 / #11239.** Edit/Read and Plan agents use main-checkout paths instead of the worktree.
- **#95122** (11 comments). Isolation checks refuse legitimate git-free Bash ("75 refusals in 3 days").
- Blogs: "Claude Code + Git Worktree Eating Your Mac's Disk? Breaking Down 152GB…" (kongchang.com). There are also several "find and remove leftover worktrees" guides, e.g. urgent.news 2026-11-25 and getcleanbit.app.

---

## 7. OpenAI Codex (app + CLI)

**Facts (learn.chatgpt.com docs, GitHub):**
- **Where and how.** Worktrees live in `$CODEX_HOME/worktrees` (configurable). "By default, Codex works in a detached HEAD state", and uncommitted changes from the source branch are applied.
- **Handoff.** Moves a chat and its code between Local and a worktree, because "Git only allows a branch to be checked out in one place at a time." This is how Codex works around git's same-branch-twice rule.
- **Retention.** Keeps the 15 most recent managed worktrees by default. It **snapshots the work before deleting** and lets you restore it. *(This is the closest any mainstream tool gets to vepo-style "cheap, restorable state".)*
- **Setup.** "Local environments" setup scripts (per-OS) live in `.codex/`. `.worktreeinclude` copies ignored files.
- **CLI.** `--worktree` was added ~Oct 2026 (issue #12862 closed 2026-10-12). Per a commenter, `codex --worktree fix-login` in 0.162.1 treats the name as the prompt.

**What users say (openai/codex issues, community forum):**
- **Setup not running:**
  - #18981, "New handoff to worktree doesn't use environments".
  - Community post: tool-created worktrees "skip the selected local-environment setup and start without .env.local, dependency state" (issue 27584).
  - #19480: cleanup script doesn't run on archive.
- **Hooks:** #27133, "Project-level .codex/hooks.json is silently ignored when Codex runs inside a git worktree."
- **Windows/WSL:** #13762 (28 comments) creates worktrees on `/mnt/c` from WSL; #18506; #32880 ACLs block linked worktrees; #55827.
- **Session state:** #19647, "worktree context leaks across all worktrees (shared chats)"; #10917, threads disappearing.
- **Location:** #10599 (21 comments), "Way to configure location of worktrees".

---

## 8. Cursor parallel agents / background agents (now Grok Build)

**Facts:**
- **Rebrand.** Cursor's docs URL `cursor.com/docs/configuration/worktrees` 308-redirects to `docs.grok.com/build/agents-window/configuration/worktrees`. Press coverage (macobserver, thenewstack, thenextweb) reports SpaceX/xAI completed a $60B all-stock acquisition of Anysphere (~Aug 2026) and renamed Cursor to Grok Build (~2026-11-30).
- **Config.** Settings keep Cursor names (`.cursor/worktrees.json`, `cursor.worktreeMaxCount`). Setup keys are `setup-worktree-unix`, `setup-worktree-windows` and `setup-worktree`.
- **Dependencies.** The docs explicitly say: "does not recommend symlinking dependencies into the worktree"; they suggest bun/pnpm/uv instead.
- **Cleanup.** Default cap of 25 worktrees per machine, cleaned every N hours. **"Cleanup does not read git status"**, so uncommitted or unpushed work can be deleted once a worktree falls outside the cap. Cleanup can also remove worktrees created outside the tool.
- **Commands.** `/best-of-n sonnet,opus,composer <task>` runs N models in N worktrees, but it "compares runs only". `/apply-worktree` brings changes back.

**What users say (forum.cursor.com):**
- `worktrees.json` setup is ignored or not run in various surfaces:
  - Agents Window/"Glass" UI (fixed ~3.1.16)
  - remote SSH ("known issue", file:// URI resolution)
  - WSL devcontainers misresolve worktree paths
  - "Failed to cd to worktree directory" on macOS
  - `$ROOT_WORKTREE_PATH` not resolving after the 3.0 `/worktree` migration
- One user found "sometimes the agent skips this step, leaving things like `.env` copies missing"; their workaround is a prompt telling the agent to run setup first.
- "the Agents UI doesn't have /worktree, /best-of-n nor respects worktrees.json as documented."

---

## 9. Vibe Kanban (BloopAI)

**Facts:**
- **Status.** Apache-2.0, 29.0k★. **"Vibe Kanban is sunsetting"** (README banner; announcement 2026-04-10). Bloop shut down, cloud features were removed after 30 days, and the code continues as a community project. Repo still active (push 2026-12-05).
- **How it works.** Kanban issues lead to workspaces. Each workspace has a worktree, branch, terminal and dev server. Inline diff comments go back to the agent, there's a preview browser, and it works with 10+ agents. Launched with `npx vibe-kanban`.

**What users say:**
- **Telemetry and privacy (HN 44533004):** analytics were on by default and collected emails and GitHub usernames ("must legally be in many jurisdictions, opt in", gpm). It was changed to opt-in after the backlash. Broad GitHub OAuth scopes were a "hard NO" (csomar).
- **Parallel edits:** parallel runs "clash while editing files simultaneously" (deepdarkforest). helsinki asked what it adds beyond terminals plus worktrees.
- **Dependent work:** PRs depend on each other; "we defo need better ways to stack and review work" (the creator, louiskw). louiskw also said a laptop slowed after 4 concurrent runs, mainly from rustc.
- **Praise:** "a game changer so far" (broast); "felt like the productivity jump from first using Cursor" (lharries).
- **Top GitHub issues:**
  - "Bring back old UI" (#2687, 39 comments)
  - "Configurable automatic cleanup of worktrees" (#765, 14 comments, open)
  - self-hosted GitLab support

---

## 10. claude-squad (smtg-ai)

**Facts:**
- Go TUI over **tmux**. Each session gets a worktree. Supports Claude Code, Codex, Gemini, Aider, OpenCode and Amp. `-y` gives experimental auto-accept.
- AGPL-3.0. 9.0k★. v1.0.20 (2026-08-20). Forked as "Loom".

**Complaints:**
- Tmux pane-capture errors are the most-commented issues (#51, 18 comments; #216; #189).
- "Project Seems Abandoned, PR's and bugs are not being accepted or fixed" (#250, Feb 2026). The maintainer replied that both founders are working full-time jobs and will focus on bug fixes.
- No dependency or port handling.
- Config-location requests (#86).

---

## 11. ccmanager (kbwo)

**Facts:**
- Node TUI that is "completely self-contained", with no tmux needed. Supports many CLI agents.
- Copies Claude Code session data between worktrees. Supports `.worktreeinclude`, status-change hooks, devcontainer integration and a multi-project view.
- MIT. 1.3k★. v4.4.11 (2026-10).

**User asks (issues):**
- Copying gitignored files on init (#7, since implemented).
- Git status per worktree (#11).
- "Fails to detect merge conflict" (#59).

---

## 12. Crystal → Nimbalyst (Stravu)

**Facts:**
- Crystal (MIT, 3.1k★) ran parallel Claude Code/Codex sessions in worktrees in an Electron app. It is **deprecated**: final v0.3.5 on 2026-02-26, with a README pointer to Nimbalyst.
- Nimbalyst is "the visual workspace for building with Claude Code and Codex". Worktree sessions are **opt-in**. The individual tier is free with an MIT core; Teams pricing is "being finalized" ($30/user/month per TrustRadius, unconfirmed).

**Notes:**
- Little independent user commentary found. Nimbalyst publishes competitor-capture posts, e.g. "Vibe Kanban After Bloop", so treat its claims as vendor-reported.

---

## 13. Sculptor (Imbue)

**Facts:**
- **Changed direction.** Launched (Show HN 45427697, 2025) as **one Docker container per agent** with "Pairing Mode" (bidirectional sync of the agent's container state into your local checkout). Today's docs say: "By default a workspace is a **git worktree**". Clone and in-place modes are under Experimental, and the Docker container backend is now "experimental". jj repos get jj workspaces.
- **Package.** MIT, 290★, v0.50.0 (2026-11-16). Mac (Apple Silicon) and Linux. Labelled a "research preview"; limited capacity for external contributions. Supports Claude Code and Pi harnesses plus any terminal agent.

**What users say (HN 45427697):**
- Pro-container: containers let agents "all execute code simultaneously (and won't destroy your machine)" (kanjun, Imbue).
- Against heavy stacks: "Running full containerized applications with many versions of Postgres at the same time sounds very heavy for a dev laptop" (_1tem).
- Idle backend CPU and memory complaints (bni).
- OrbStack wasn't detected (jwong_).

*(Inference: Sculptor's retreat from containers to worktrees is a meaningful signal. Container-per-agent was too heavy or slow for the local inner loop, which is the gap vepo claims to fill: isolation without container cost.)*

---

## 14. uzi (devflowinc)

**Facts:**
- Go CLI + tmux + worktrees. `uzi.yaml` takes a `devCommand` with `$PORT` and a `portRange: 3000-3010`, so it does **automatic dev-server port management**. Also auto-confirms agent prompts, and has checkpoint and merge.
- MIT, 582★. **Last push 2025-06-04, so dormant.**

---

## 15. gwq / git-worktree-runner (gtr) / workmux / similar CLIs

- **gwq** (d-kuro), Apache-2.0, 485★.
  - Fuzzy-finder worktree manager with a global worktree layout.
  - Per-repo `copy_files` and `setup_commands`.
  - Shell integration (no PowerShell).
- **git-worktree-runner / `gtr`** (coderabbitai), Apache-2.0, 1.8k★.
  - Bash 3.2+, portable to macOS, Linux and Windows.
  - Per-branch config copying, dependency install, editor/AI launch, `gtr clean --merged`.
  - Recent commits fixed security issues ("VULN-565 copy escape", "VULN-566 trust reuse").
  - **Repo is archived** after v3.1.0 (2026-11-17). No successor repo found.
- **workmux** (raine), MIT, 3.1k★, v0.1.286.
  - Worktrees plus tmux windows or Zellij tabs.
  - The README states the pain plainly: "New worktrees start broken (no `.env`, no `node_modules`, no dev server)". It answers with file copy, **dependency symlinks** and post-create hooks.
- **Others seen on HN** (all thin wrappers, one worktree per task): wt (pldpld), agent-worktree, cwt, git-lanes, Agentastic.dev, Shikigami, ChatML, Canopy, Pane, jmux, par (coplane), parallel-code (1.1k★), agent-deck (1.4k★).

---

## 16. Notable 2026 entrants (the actual market leaders now)

- **Orca** (stablyai/orca), MIT, **173k★**, created 2026-03.
  - Desktop (macOS/Windows/Linux), CLI, mobile and a Remote Orca Server; SSH/WSL worktrees.
  - Its README says you can "give a worktree its own cloud VM".
  - Worktrees: background `git fetch` + `git worktree add`; `.worktreeinclude` (literal paths only); `worktree.sharedDirectories` to symlink `node_modules`/caches; "Worktree Shared Paths" using **APFS clone-copy** when possible, else a symlink.
  - No documented port allocation.
  - Auto-cleanup rules are off by default.
  - HN users say it imports Conductor; one reports "UI bugs" after a week (sbarre).
- **T3 Code** (pingdotgg/t3code), MIT, **96k★**.
  - Control plane for Claude Code, Codex, Cursor, Grok, OpenCode etc. Desktop, web and mobile; remote via Tailscale or T3 Connect.
  - "Each thread can work in its own worktree."
  - A secondary source notes worktrees "isolate files and branches but not network ports or databases."
- **Herdr** (herdrdev/herdr), Apache-2.0, **55k★**.
  - "The runtime your coding agents live on": a persistent multi-machine terminal server. "herdr doesn't wrap or replace [agents]; it owns their terminals."
  - No built-in isolation model.
- **Paseo** (getpaseo/paseo), 27.8k★.
  - Daemon plus desktop, mobile, web and CLI clients. A worktree per agent, and agents can create worktrees and launch other agents.
  - No telemetry, self-hosted.
- **Emdash** (generalaction), Apache-2.0, 6.4k★.
  - Desktop, worktrees local or over SSH; macOS, Windows and Linux.
- **cmux** (manaflow-ai), GPL, 29k★.
  - Ghostty-based macOS terminal with per-tab branch, PR and listening-port display, plus agent notifications. No isolation.
- **Intent** (Augment).
  - Spec-driven Coordinator, Implementors and Verifier, with a worktree per "Space". macOS public beta. Vendor-sourced only.
- **Dagger container-use**, Apache-2.0, 4.1k★.
  - Container plus git branch per agent over MCP. **No release since v0.4.2 (2025-08)**.

---

## 17. Riftri and Parhel (named in docs/COMPARISON.md): verification

**Both exist.** Neither is a significant market presence.

- **Riftri**: https://github.com/assistant-ui/riftri, MIT, **35★**, 691 commits, no GitHub releases, created 2026-09-08 under the assistant-ui org.
  - Tagline: "Lightweight Git workspaces for parallel development."
  - Model: "an immutable base at an exact Git tree," with each view layering private changes. The backend is APFS clones, Btrfs/XFS reflinks, kernel OverlayFS or ReFS block cloning. It "never silently falls back to a full copy." Each view is a **real linked worktree**.
  - Commands: `riftri worktree add`, `riftri enable`, `riftri exec`.
  - Says it is "not a security sandbox" and "doesn't manage commits, branches, merges, or pushes."
  - **Its docs say nothing about carrying ignored dependency dirs (`node_modules`)**. It optimizes *tracked-file* materialization. COMPARISON.md's "Yes (CoW deps)" is **unverified for Riftri**.
- **Parhel**: https://github.com/myrk-kale/parhel, MIT, **12★**, v0.4.1 (2026-10-24), created 2026-10-22. Single author.
  - `git parhel add <path> --new-branch …` makes an ordinary worktree, then CoW-clones the **whole current working tree including ignored dirs** (`node_modules/`, `target/`, `.venv/`).
  - Self-reported: 0.5 s and ~8 MiB extra disk, vs 6.9 s and 383 MiB for worktree + `cp -R`.
  - Limits from its README:
    - same volume only
    - sparse checkout refused
    - **`post-checkout` hooks do not run**
    - destinations inside a submodule refused
    - ext4 needs a "store" setup
  - COMPARISON.md's description fits Parhel.
- **COMPARISON.md misses Rift** (https://github.com/anomalyco/rift, 1.4k★, v0.0.13). It comes from the OpenCode org and **ships as OpenCode V2's workspace backend**.
  - Takes a CoW snapshot of the *whole working state* (detached HEAD, index preserved).
  - Filtered by default (omits `node_modules`, `target`, venvs, `dist`); `--copy-all` for an exact copy.
  - `.rift.toml` lifecycle hooks with `RIFT_ID` for per-workspace `docker compose -p` projects.
  - Parent/child lineage (`rift ancestors`), trash plus `gc`.
  - This is the most credible "CoW workspace" competitor and should replace or supplement the Riftri/Parhel row.
- Related small projects: chrisbanes/grove (archived), git-sprout, git-warp, `cow` (joeinnes, APFS "pastures" with MCP), iso-code. A blog post ("Sparse worktrees on a 6 GB repo") reports ~4 s per worktree with sparse checkout plus CoW deps, vs ~50 s with `npm ci`.

---

## 18. Recurring pain points (cross-tool)

Sorted by how often they appear across HN threads, issue trackers and forums.

1. **Review is the bottleneck, not isolation.**
   - "review is hands down the biggest bottleneck" (Areibman, HN 45489884).
   - "Doesn't human review time become a bottleneck?" (Superset HN).
   - "generates way too much code for me to review" (Vibe Kanban HN).
   - "two or three is the practical limit" (blog).
   - Tools respond with diff viewers and line-comment-to-agent (Paradev, Orca, Vibe Kanban, Conductor).
2. **Missing environment in fresh worktrees.** No `.env`, no deps, no build cache ("New worktrees start broken", workmux). Every tool invents its own fix: `.worktreeinclude` (Claude Code, Codex, Orca, ccmanager, Worktrunk), setup scripts (Conductor, Paradev, Codex, Cursor, gwq) or CoW copies (Worktrunk, Orca, Parhel, Rift).
3. **Setup scripts silently not running.** Cursor (many forum threads), Codex (#18981, community post), Claude Code subagent paths. Users fall back to prompting the agent to "run setup first".
4. **Shared runtime state.** DB, Redis and ports: "ten different copies of my database"; "constrained by the same local dev setup (DB, services, ports)"; "manage the ports". Only Conductor (`$CONDUCTOR_PORT` ranges), uzi (`portRange`) and Worktrunk (`hash_port`) allocate ports. Paradev explicitly does not. Nobody isolates DBs except container tools (container-use; Sculptor's old mode).
5. **Disk bloat and leaked worktrees.**
   - Claude Code #26725 (never cleaned), "152 GB" blog, cleanup guides.
   - Vibe Kanban #765 asks for auto-cleanup.
   - Cursor's cap-based cleanup **ignores git status** (data-loss risk).
   - Codex caps at 15 but snapshots first.
6. **Hooks and config leakage through the shared `.git`.** `core.hooksPath` rewritten (Claude Code #27474, #88747), Codex hooks ignored in worktrees (#27133), Parhel skips `post-checkout`, Claude Code skips repo filter drivers (LFS pointers).
7. **Session, memory and path confusion.** Agents edit main-checkout paths (Claude Code #36182, #11239, #33045), memory and history fragmented per path (#34437, #52113), Codex shared-chat leaks (#19647).
8. **Same-branch-twice and branch locks.** Codex adds Handoff and detached HEAD specifically to dodge this. Stale worktrees block `git branch -D`.
9. **Merge conflicts deferred to the end, and stacked/dependent work.** "merge hell" (babyshake), "we defo need better ways to stack and review work" (Vibe Kanban creator), and "most tools don't simplify Git merges or conflicts to main."
10. **Resource exhaustion.** "10 parallel rust builds would kill my computer"; laptop slows after 4 runs (rustc); container-per-agent "very heavy".
11. **Vendor churn and trust.** Conductor→Meta, Vibe Kanban sunset, Crystal deprecated, gtr archived, claude-squad "abandoned?", Cursor→Grok Build. Also telemetry and OAuth-scope backlash (Vibe Kanban), forced login (Paradev #2685, Conductor signups closed). Users explicitly prefer open source and self-hostable tools after Conductor.
12. **Windows/WSL and remote.** Codex WSL worktree issues, Cursor SSH/WSL failures, Paradev has no Windows, Conductor is macOS only.

---

## 19. What this means for vepo

### Where these tools beat vepo's UX today

- **Zero-concept onboarding.**
  - Everyone already understands "a branch in a folder". `wt switch -c -x claude feat`, `claude -w feat` and a "+" button in Orca, T3 Code or Paradev need no new mental model.
  - vepo asks users to learn Deltas, Virtual Checkouts, compose, land, lease and backends.
  - The market rewards the agent UI layer (mobile, notifications, remote, diff review). Isolation is treated as plumbing.
- **Real directories that IDEs, LSPs and humans can open.** Orchestrators sell "open the worktree in your editor", dev-server previews and in-app browsers. vepo's ephemeral checkouts and Direct Mode are agent-first; a human-inspection story (persistent views, opening in an editor) is less obvious.
- **Interactive TTYs.** Every orchestrator is fundamentally a PTY or terminal manager (tmux, Ghostty, xterm.js). COMPARISON.md admits `vepo run` isn't a real PTY. For interactive agent sessions this is a hard blocker.
- **Review and PR flow.** Diff viewers with line comments back to the agent, PR creation and CI-check feedback are table stakes in GUIs. vepo has `diff`, `conflicts` and `land`, but no review surface.
- **Ecosystem integration points.**
  - Worktrunk ships plugins for Claude Code, Codex, OpenCode and Gemini.
  - Rift ships *as* OpenCode's workspace backend.
  - Claude Code's `WorktreeCreate` hook lets anyone replace git worktrees.
  - These are the distribution channels, and competitors are already in them.
- **Warm deps and ports are no longer unique.**
  - Worktrunk does reflinked `target/`/`node_modules` plus `hash_port`.
  - Orca does APFS clone-copy shared paths.
  - Parhel and Rift do whole-tree CoW.
  - Conductor does per-workspace port ranges.

  vepo's "warm build cache" column needs a sharper claim than "Yes vs Hook-dependent". COMPARISON.md should be corrected.

### Where vepo has a real opening

1. **Be the substrate under the orchestrators, not another orchestrator.**
   - Claude Code's `WorktreeCreate`/`WorktreeRemove` hooks and Rift's OpenCode plugin show the integration seam exists.
   - Paradev, Orca, T3 Code and Conductor all say "worktrees do not sandbox processes".
   - A `vepo` backend that returns a checkout path from `WorktreeCreate`, and an OpenCode/Worktrunk-style plugin, would put vepo under the 100k-star tools without competing with their UI *(inference; recommend prototyping the Claude Code hook first, since its contract is just "print a directory")*.
2. **Pain points that file-level CoW tools cannot solve:**
   - **Stacked/dependent work and pre-merge conflict detection.** No tool here composes N agents' changes before landing. All defer to line-based git merges at PR time. `vepo compose` / `vepo verify agent-a agent-b -- test` speaks directly to "merge hell" and "we need better ways to stack". It is the most differentiated feature, and nobody else has it.
   - **Same branch twice, cheap forks and rewinds.** Codex built Handoff and detached HEAD plus snapshot-before-delete to approximate this. Deltas are natively forkable and restorable.
   - **No leaked state.** Ephemeral checkouts can't accumulate 152 GB of stale worktrees or locked branches, and there is no git-status-blind cleanup deleting work (Cursor). A content-addressed delta survives checkout deletion. This should be marketed explicitly against #26725-style complaints.
   - **Hooks and config isolation.** vepo never writes into the shared `.git` config per agent, so the `core.hooksPath` leakage class of bugs can't happen. Worth verifying and stating.
   - **Write-guarding.** Claude Code admits `cp` and redirects into the main checkout slip past its checks. vepo's Seatbelt/overlay write-guard and `--readonly tests/` are real enforcement. Plain worktree tools have nothing comparable.
3. **Ports, DBs and services.** This is the most-requested missing feature in every orchestrator thread. Only Conductor, uzi and Worktrunk allocate ports, and nobody locally isolates DBs short of containers (which Sculptor just retreated from). vepo's `[services.*]` plus per-slot isolation, done well and lighter than Docker, is a credible wedge.
4. **Trust and longevity.** After Conductor, Vibe Kanban, Crystal and gtr went away, users explicitly prefer open, local, no-login tools. vepo should lean on open source, local-first, no telemetry and plain git export ("your work is always a git branch").

### Concrete corrections for docs/COMPARISON.md

- **Worktrunk row.** Dependencies are not "Hook-dependent": it has built-in reflink `copy-ignored`. Port handling is via `hash_port`. Split Worktrunk (CLI) from Conductor/Paradev (GUI); note Conductor's Meta acquisition and Cloud shutdown, and Superset→Paradev (MIT).
- **Riftri/Parhel row.** Both exist but have 12–35★. Riftri's dependency CoW is unverified (it optimizes tracked files). **Add Rift (anomalyco, 1.4k★, OpenCode backend)**, which is the more important competitor.
- **Add an "agent control planes" row** (Orca 173k★, T3 Code 96k★, Herdr 55k★, Paseo 28k★). They all use plain worktrees underneath, so they are potential vepo hosts.
- **Claude Code/Codex/Cursor native.** Mention `WorktreeCreate` hooks (an integration point), Codex snapshot-before-delete, and Cursor's git-status-blind cleanup.

---

## 20. Sources

**Primary docs and READMEs**
- git worktree manual: https://git-scm.com/docs/git-worktree
- Claude Code worktrees: https://code.claude.com/docs/en/worktrees
- Codex worktrees: https://learn.chatgpt.com/docs/environments/git-worktrees ; local environments: https://developers.openai.com/codex/app/local-environments
- Cursor/Grok Build worktrees: https://docs.grok.com/build/agents-window/configuration/worktrees.md (redirect from cursor.com/docs/configuration/worktrees)
- Worktrunk: https://github.com/max-sixty/worktrunk , https://worktrunk.dev/step/
- Conductor docs: https://www.conductor.build/llms-full.txt ; announcement: https://www.conductor.build/announcement ; YC launch: https://www.ycombinator.com/launches/OHk-conductor-run-a-bunch-of-claude-codes-in-parallel
- Paradev/Superset: https://github.com/ParadevAI/Paradev (README via https://raw.githubusercontent.com/superset-sh/superset/main/README.md)
- Vibe Kanban: https://github.com/BloopAI/vibe-kanban ; shutdown: https://vibekanban.com/blog/shutdown
- claude-squad: https://github.com/smtg-ai/claude-squad
- ccmanager: https://github.com/kbwo/ccmanager
- Crystal: https://github.com/stravu/crystal ; Nimbalyst: https://nimbalyst.com/crystal , https://nimbalyst.com/pricing/
- Sculptor: https://github.com/imbue-ai/sculptor , docs/help/workspaces.md in repo
- uzi: https://github.com/devflowinc/uzi
- gwq: https://github.com/d-kuro/gwq
- git-worktree-runner: https://github.com/coderabbitai/git-worktree-runner
- workmux: https://github.com/raine/workmux
- Orca: https://github.com/stablyai/orca , https://orca.dev/docs/model/worktrees
- T3 Code: https://github.com/pingdotgg/t3code
- Herdr: https://github.com/herdrdev/herdr
- Paseo: https://github.com/getpaseo/paseo
- Emdash: https://github.com/generalaction/emdash
- cmux: https://github.com/manaflow-ai/cmux
- container-use: https://github.com/dagger/container-use
- Intent: https://docs.augmentcode.com/intent , https://augmentcode.com/blog/intent-a-workspace-for-agent-orchestration
- Riftri: https://github.com/assistant-ui/riftri , https://raw.githubusercontent.com/assistant-ui/riftri/HEAD/PROJECT.md
- Parhel: https://github.com/myrk-kale/parhel , https://docs.rs/parhel/latest/parhel/
- Rift: https://github.com/anomalyco/rift

**Hacker News**
- Superset Show HN: https://hn.svelte.dev/item/46368739
- Vibe Kanban Show HN: https://hn.svelte.dev/item/44533004
- Sculptor Show HN: https://hn.svelte.dev/item/45427697
- Conductor is joining Meta: https://news.ycombinator.com/item?id=50369503
- Embracing the parallel coding agent lifestyle: https://news.ycombinator.com/item?id=45489884
- Ask HN: Does git worktree help with parallel dev?: https://news.ycombinator.com/item?id=46510462
- Show HN wt: https://news.ycombinator.com/item?id=46765489 ; Agentastic: https://news.ycombinator.com/item?id=46501758 ; ChatML: https://news.ycombinator.com/item?id=47303711 ; git-lanes: https://news.ycombinator.com/item?id=47285631 ; Shikigami: https://news.ycombinator.com/item?id=48966140

**GitHub issues (user voice)**
- Claude Code: #12513 https://github.com/anthropics/claude-code/issues/12513 ; #21236 ; #26725 https://github.com/anthropics/claude-code/issues/26725 ; #27474 https://github.com/anthropics/claude-code/issues/27474 ; #88747 https://github.com/anthropics/claude-code/issues/88747 ; #33045 ; #34437 https://github.com/anthropics/claude-code/issues/34437 ; #36182 ; #11239 ; #52113 https://github.com/anthropics/claude-code/issues/52113 ; #95122 https://github.com/anthropics/claude-code/issues/95122
- Codex: #12862 https://github.com/openai/codex/issues/12862 ; #18981 https://github.com/openai/codex/issues/18981 ; #19480 ; #19647 ; #27133 https://github.com/openai/codex/issues/27133 ; #13762 https://github.com/openai/codex/issues/13762 ; #10599
- Codex community: https://community.openai.com/t/codex-worktrees-need-a-runtime-preflight-for-missing-env-files/1393774
- Vibe Kanban: #765 https://github.com/BloopAI/vibe-kanban/issues/765 ; #2687
- claude-squad: #250 https://github.com/smtg-ai/claude-squad/issues/250 ; #51
- Paradev: #405, #1513, #2685 (https://github.com/ParadevAI/Paradev/issues/2685)
- Worktrunk: #926 https://github.com/max-sixty/worktrunk/issues/926

**Forums and blogs**
- Cursor forum: https://forum.cursor.com/t/worktrees-json-ignored-in-cursor-agents-glass-ui/158383 ; https://forum.cursor.com/t/cursor-fails-to-detect-worktrees-json-in-remote-setup/149227 ; https://forum.cursor.com/t/root-worktree-path-not-resolving-in-worktrees-json-after-cursor-3-0-worktree-migration/156856 ; https://forum.cursor.com/t/worktrees-json-does-not-work-macos/148649
- Cursor → Grok Build: https://www.macobserver.com/news/spacex-renames-cursor-to-grok-build-with-a-faster-interface-and-new-ai-coding-tools/ ; https://thenextweb.com/news/spacex-cursor-acquisition-official-60-billion ; https://thenewstack.io/spacex-cursor-grok-build/
- Paradev rename/funding: https://thebridge.jp/2026/10/paradev-superset-yc-parallel-coding-agents-seed-funding
- Conductor reviews: https://madewithlove.com/blog/conductor-running-multiple-ai-coding-agents-in-parallel.md ; https://www.morphllm.com/conductor-ai-coding (The New Stack hands-on review returned 403)
- Disk: https://kongchang.com/en/articles/claude-code-git-worktree-eating-your-mac-s-disk-breaking-down-152gb-and-how-to-clean-it-safely ; https://getcleanbit.app/guides/claude-code-worktrees-disk-space-mac/ ; https://dev.to/fastlog/claude-code-cursor-and-codex-eating-disk-space-on-your-mac-heres-where-it-goes-51a7
- Worktree pitfalls: https://www.augmentcode.com/guides/git-worktrees-parallel-ai-agent-execution ; https://vivecuervo7.github.io/dev-blog/p/sparse-worktrees/ ; https://spin.atomicobject.com/git-worktrees-untracked-files/
- T3 Code: https://flaviocopes.com/t3-code ; https://betterstack.com/community/guides/ai/t3-code/

**Not accessible:** reddit.com (blocked for my search/fetch tools), x.com (login wall), thenewstack.io review (403), vibekanban.com/blog/shutdown via www (TLS error; content confirmed via search snippets).
