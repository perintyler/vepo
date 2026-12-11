# 11 — Landscape: VCS layers and semantic/structural merge

*Competitive review for vepo. Research date: 2026-12-10. Scope: change representation and merge (jj, GitButler, Sapling/EdenFS, Pijul, Mergiraf, Weave and the Ataraxy stack, SemanticMerge, IntelliMerge and academic structured merge, Graphite, Zed Delta). Execution-layer tools are covered elsewhere.*

**Evidence labels.** **[V]** means I checked it against a primary source: release notes pulled via the GitHub or Codeberg API, official docs, the paper's own text, or the issue tracker. **[S]** means a secondary source (blog, news, third-party summary). **[I]** means my own inference. Third-party opinions are reported as opinions.

---

## 0. Executive summary

1. **jj has partly caught up with vepo's execution story, and COMPARISON.md is out of date.**
   - `jj run` shipped in **v0.43.0 (2026-07-02)**. It runs a command over a set of changes, each in "their own private working copy", and writes the resulting edits and conflicts back into the revisions [V].
   - `jj file edit` / `jj file delete` (edit files in any revision without touching the working copy) shipped in **v0.46.0 (2026-10-07)** [V].
   - `jj file search` (grep over a revision, no checkout needed) exists, and `-n` line numbers were added in v0.44 [V].
   - jj's conflicts are an algebra: N-sided `A+(C-B)+…` terms that cancel and simplify on rebase [V]. They are not merely "line-based".
2. **GitButler added worktrees in 0.23.0 (2026-10-27).** It is no longer one shared directory. It now offers both "parallel branches" (shared directory) and linked worktrees for full isolation. `but worktree recycle` (0.23.5) reuses archived worktrees *with their build output and dependencies* [V]. COMPARISON.md's main criticism of GitButler is now outdated.
3. **The closest competitor to vepo's change-algebra idea is not in COMPARISON.md: the Ataraxy Labs stack.** It combines:
   - `sem`: entity-level semantic diff and blame, about 3.7k stars [V].
   - `weave`: entity merge driver for git and jj, about 1.4k stars [V].
   - `weave_patch`: extracts "typed entity operations" and applies them to drifted files [V].
   - `land`: merges agent branches and runs only the affected tests on the merged result, in a microVM [V, self-described].
   - `merge-laws`: Lean 4 proofs of weave's entity-merge laws, differentially tested against the binary [V].

   **Zed's Delta/DeltaDB** (operation-level history for agent sessions, beta since Aug/Sep 2026) is a second new entrant in "change representation for agents" [V/S].
4. **The evidence on semantic merge is mixed.**
   - Structured merge reliably removes some spurious conflicts.
   - On real project histories, *full* resolution rates are modest: Mergiraf fully resolved **428 of 7,415 (5.8%)** conflicting Linux-kernel merges [V, LWN]. Weave's own real-world run shows **344 wins / 4,971 file merges with 86 regressions** [V, self-reported].
   - Every serious study finds the trade-off: **fewer false-positive conflicts, more false negatives** (silently wrong merges).
   - Brun et al. found that **33% of conflicts are higher-order** (build or test), which no textual or AST merge can see [V].
5. **Silently wrong merges are a live, documented problem in today's Tree-sitter mergers.** Mergiraf has at least 8 open "silent wrong merge" issues filed in 2026 [V]. Weave fixed "same-named function added at different positions … silently duplicated (exit 0)" (#107) and "hollow import" (#166) [V]. vepo's Tier-1 ops (`AddDecl`, import merging, "commutative unordered collections") fall into the same bug classes.
6. **Strategic implication [I].**
   - vepo's defensible edge is *not* "AST merge" on its own. Mergiraf and Weave are free, mature-ish, and already plug into git and jj.
   - The edge is **compose → project → verify in one local loop**: merges are speculative and test-gated, never trusted blind.
   - vepo should interoperate with jj and git (export to them, act as or consume a jj merge tool) rather than pose as a replacement VCS. It should also benchmark against Mergiraf, Weave and jj, not only `git merge`.

---

## 1. Summary table

| Tool | Layer / model | Agent story (Dec 2026) | Maturity / adoption | Key strength | Key weakness |
|---|---|---|---|---|---|
| **Jujutsu (jj)** | Git-compatible VCS. Working copy is a commit. Op log. Conflicts are N-sided tree algebra stored in commits | Workspaces (one per agent). `jj run` with private working copies (v0.43). `jj file edit/search` without checkout. Many community skills and hooks (agent-jj, jj-workflow, wsg, jj-navi) | v0.48.0 (2026-12-03). About 32.9k GitHub stars. jj-cli has about 38.8k recent crates.io downloads [V]. Monthly releases with frequent breaking changes | Undo/op log. Auto-rebase. Conflicts never block. Mergiraf is a built-in merge tool | Agents default to git. Stale-workspace errors. UI churn. No hooks, submodules or LFS (per a third-party compatibility summary) |
| **GitButler (`but`)** | Git client. Several branches applied at once to one working directory ("parallel/virtual branches"). Hunk-to-branch assignment with dependency locks. Op log/undo | Claude Code hooks (1 session = 1 branch). `but` CLI + `but agent setup` skills (Claude, Amp …). **Linked-worktree support since 0.23** | 0.23.5 (2026-11-20). About 22.1k stars. a16z investment (Apr 2026) [S]. Fair-source license | Zero-setup parallelism for independent tasks. `absorb`, `undo`, JSON CLI | Shared dir is "not runtime isolation" (own docs). Same-file interference. Hooks routing bugs (#13297) |
| **Sapling + EdenFS** | Mercurial-derived client (`sl`) for Git repos. EdenFS lazy virtual FS. Mononoke server | None specific. EdenFS is the reference for "virtual checkout" | `sl` is usable on Git repos. **EdenFS and Mononoke are "not yet supported publicly"** (README) [V] | Scales to Meta's monorepo. Stacks/ISL UX | EdenFS is not a supported product outside Meta. Heavy daemon |
| **Pijul** | Patch theory. Commuting patches. Conflicts are first-class | None | Still **1.0.0-beta.26** (2026-10-30). About 2.1k recent crates.io downloads [V] | Sound algebra (patches commute, associative merges) | Not Git-native. Small ecosystem. Text-level only |
| **Mergiraf** | Git/jj merge driver. Line merge first, then a Tree-sitter + GumTree structural fallback. About 33 languages | Used through git/jj. `jj resolve --tool mergiraf` built in since jj 0.27 [V/S] | v0.20.0 (2026-09-26). About 10.4k recent crates.io downloads [V]. LWN coverage | Conservative design. `mergiraf review`. Broad language support | Low full-resolution rate on real history (5.8% on the kernel). Open silent-wrong-merge bugs |
| **Weave (+ sem, land)** | Entity-level 3-way merge (functions, classes, keys). Driver for git and jj. MCP tools. Experimental CRDT claims | Built explicitly for parallel agents. MCP `weave_preview/check/land/patch`. `land` = merge + affected-test CI | Repo created 2026-02. About 1.4k stars (sem about 3.7k). HN launch 188 pts / 122 comments | Agent-native. Typed entity ops. Lean proofs of merge laws | Young. Claims experimental. Self-reported benchmarks. Real-world regressions (86/4,971) |
| **SemanticMerge / Unity VCS** | Proprietary semantic merge (method-level, move detection) | None | Standalone product **discontinued 2022-04-05**. Lives on inside Unity Version Control [S] | Pioneer of "moved method" merges | Closed, tied to Unity VCS |
| **IntelliMerge / jDime / Spork / LastMerge / d3j** | Research structured or refactoring-aware merge (mostly Java) | None | Research prototypes | Quantified evidence base | Mostly Java. Replication gaps (IntelliMerge) |
| **Graphite** | Stacked PRs + AI review | Acquired by Cursor (2025-12-19) [S]. Positioned as the review/merge layer for agent output | Commercial | Review and merge-queue workflow | Not a change-representation layer |
| **Zed Delta / DeltaDB** | Operation-level history that replicates agent conversations and worktrees in real time. Sits beside git | Delta app (Claude Code harness first), cloud runners | Private beta 2026-08-12, then "public beta" post 2026-09-16 [V/S] | Edit-level provenance. Multiplayer | Early. Conflict semantics unspecified publicly |

---

## 2. Jujutsu (jj)

**What it is.** A Git-compatible VCS, started at Google by Martin von Zweigbergk. Its core ideas:
- The working copy is automatically snapshotted as a commit.
- Every repo mutation is recorded in an **operation log** (`jj op log`, `jj undo`/`redo`, `jj op restore`).
- Descendants auto-rebase.
- Conflicts are first-class data inside commits.

**Conflict model [V]** ([docs](http://docs.jj-vcs.dev/latest/technical/conflicts/)).
- A conflicted commit stores an odd-length list of trees, interpreted as `A + (C−B) + (E−D)…`.
- Nested conflicts flatten, and cancelling terms simplify. For example, rebasing `C+(B−A)` onto D simplifies to `D+(B−A)`.
- Conflicts can be committed, rebased, pushed (`--allow-conflicts`, added in 2026) and resolved later.
- Within a file, jj recurses into hunks (textual). Structure-aware resolution is delegated to external tools: `jj resolve --tool mergiraf` works with zero config since 0.27 [S, jj wiki], Weave ships a jj merge-tool config [V], and there is a built-in `:editor` tool for N-sided conflicts in v0.47 [V].
- Caveat in jj's own docs: the "same-change rule" auto-resolves identical changes "which can lose changes in some cases" [V].

**2026 changes relevant to vepo [V, from GitHub release notes]:**
- **v0.43.0 (2026-07-02): `jj run`.** "allows you to run a command over a set of changes, each with their own private working copy; the commands may update the working copy and changes/conflicts are propagated accordingly, e.g. `jj run -- cargo check`."
  - Later releases added `--ignore-changes`, `--passthrough`, `--ignore-errors` (v0.44), sparse-pattern support (v0.46), conflict materialization fixes (v0.47) and `--keep-changes` (v0.48).
  - The man page says working copies are reused, keeping build artifacts, unless `--clean` is passed [S].
  - This is vepo's "run in an ephemeral checkout, then lift writes back into the change", minus Tree-sitter lifting and OS sandboxing.
- **v0.46.0 (2026-10-07):** `jj file edit` / `jj file delete` "for editing files in any revision without needing to change the working copy". Also `jj workspace add --colocate` (creates real git worktrees) and `jj workspace remove`. `jj undo` now refuses cross-workspace operations unless `--allow-cross-workspace` is passed.
- **v0.37+:** `jj file search` (grep a revision). v0.44 added per-line output and v0.47 added `-n`.
- **v0.46:** diff hunk headers include "nearby source symbols for many common programming and markup languages" (light syntax awareness).
- **v0.48.0 (2026-12-03):** `jj workspace add` now bases the new working copy on the closest immutable ancestor (a breaking change).

**Agent usage patterns (what people actually do).**
- **One workspace per agent.** This is the near-universal advice; the Netresearch skill rule is "one jj workspace per concurrent agent (never a shared working copy)" ([Alpha Insights](https://alpha-insights.pages.dev/posts/parallel-claude-code-with-jujutsu), updated 2026-09). Single-directory `jj new`/`jj edit` switching is not concurrent.
- **Tooling ecosystem.** [wsg](https://github.com/jarvvski/wsg) (workspace pool), [jj-workflow](https://github.com/msmorgan/jj-workflow) (maps Claude Code worktree isolation to jj workspaces; a PreToolUse guard), [agent-jj](https://docs.rs/crate/agent-jj/0.5.1) (git guard, workspace creation and cleanup hooks), jj-navi, and [jjq local merge queue](https://pauladamsmith.com/blog/2026/02/introducing-jjq-a-local-merge-queue-for-jj.html) (Feb 2026).

**Praise.**
- "intuitive to work with from day one, unlike git worktrees" (workspaces). Op log as the safety net for agent mistakes ([Paul Smith](https://pauladamsmith.com/blog/2026/02/introducing-jjq-a-local-merge-queue-for-jj.html)).
- "Work is never lost, because Claude's workspace is a commit" ([Alpha Insights](https://alpha-insights.pages.dev/posts/parallel-claude-code-with-jujutsu)).
- LWN reader: jj made every git operation "easier, faster, and safer" ([LWN comments, Sep 2026](https://lwn.net/Articles/1096096/)).

**Complaints.**
- **Stale working copies and hangs** ([olafurpg, Jan 2026](https://geirsson-com.pages.dev/jj-workspaces)): "Never edit a jj change that is an ancestor of another workspace." Also "all jj command[s] would hang for several minutes". An agent asked to debug the hang ran `rm -rf .jj`.
- **Agents fall back to git.** Agents are "always confused about JJ and fall back to git too often", and worktree-based tools (Claude Desktop) break under jj workspaces (HN comment via search, not re-verified). Several skills exist solely to stop git fallback ([tessl jj skill](https://tessl.io/registry/skills/github/joshuadavidthomas/agent-skills/jj)).
- **Lost work.** HN user: lost changes after only running `jj status`/`jj log` in Cursor, "often times with a message about a stale workspace" ([hn.svelte.dev/item/45083952](https://hn.svelte.dev/item/45083952)). Unverified cause.
- **No git hooks, submodules, LFS, `.gitattributes` or partial clone; mixed jj/git mutations create divergent changes** ([Wavect, updated 2026-12-04](https://wavect.io/blog/git-worktrees-vs-jujutsu-ai-coding-agents/)) [S]. Note that this source also says jj lacks git worktree support, which v0.46 `--colocate` contradicts.
- **Committing conflicts is contested.** Critics on LWN dislike storing conflicts in commits; they also cite UI churn that makes jj "unsuitable for CI" ([LWN](https://lwn.net/Articles/1096096/)).
- **Workflow gaps.** No GitHub PR sync for stacks; the habit of starting a new revision "before you (or your LLM) touch the repo" ([HN](https://hn.nuxt.dev/item/44093334)).
- **jj is not a sandbox.** "JJ preserves state, it does not limit what a process can touch" ([Medium](https://medium.com/@shrmtv/git-wasnt-designed-for-agents-7a5aaa11698f)) [S].

**Maturity.** About 32.9k GitHub stars and jj-cli about 180k all-time / 38.8k recent crates.io downloads [V]. Mozilla documents jj for Firefox contributors [S]. Google internal adoption is widely repeated but I found no primary 2026 Google source [S].

---

## 3. GitButler (`but`)

**Model.**
- Several branches are applied at once to a single working directory. Uncommitted hunks are *assigned* to branches.
- A hunk-dependency engine (`but-hunk-dependency`) **locks** a hunk to a branch when it cannot be applied without conflict elsewhere [S, third-party skill pages + crate description]. "If wanted and unwanted edits are in the same diff hunk, GitButler cannot split that hunk" [S].
- Op log with `but undo`. `absorb`, stacked branches.

**Agent integrations [V].**
- Claude Code hooks (2025): each session gets its own branch, with one commit per chat round ([blog](https://blog.gitbutler.com/parallel-claude-code)). The Agents tab arrived in 0.16.
- `but` CLI (0.19, 2026-02-05) with `but skill install`, later `but agent setup` (Amp support in 0.23.2).
- Docs: [parallel agents](https://docs.gitbutler.com/ai-agents/parallel-agents).
- **0.23.0 (2026-10-27): linked worktree support.** "Parallel branches are light & fast while worktrees offer full code isolation." Changes, commits and branches move between worktrees. `but worktree recycle` (0.23.5) "reuses a clean archived worktree … and keeps its build output and dependencies". GitButler no longer requires the `gitbutler/workspace` ref.

**Praise** ([Trigger.dev, Eric Allam, 2026-04-16](https://trigger.dev/blog/parallel-agents-gitbutler)).
- Worktrees broke on ports, shared Postgres/Redis/ClickHouse state, and disk (9.82 GB for two worktrees).
- With GitButler, "dev server, database, and tests work without per-branch setup".
- `--json`, `absorb`, and `but undo` suit agents.
- They taught Claude the CLI via a skill instead of hooks, because "hooks assume one session = one branch".

**Complaints and limits.**
- Same-file edits by agents on different branches interfere; maintainers confirmed the risk (Trigger.dev).
- No build-config isolation, and stateful tests collide (Trigger.dev).
- Official docs: "Parallel GitButler branches are not runtime isolation" and can "hide accidental dependencies."
- Hook routing bug: a Claude session bound to a branch does not route changes there ([#13297](https://github.com/gitbutlerapp/gitbutler/issues/13297), open Apr 2026, per goodfirstissue mirror) [S].
- Long-standing: worktree/bare-repo support request ([#10677](https://github.com/gitbutlerapp/gitbutler/issues/10677)), now largely addressed by 0.23.

**Maturity.** About 22.1k stars [V], fortnightly releases, a16z-backed ([a16z, 2026-04-08](https://a16z.com/announcement/investing-in-gitbutler/)) [S]. License is fair-source (GitHub reports NOASSERTION) [V/S].

**Relevance to vepo [I].** GitButler's hunk assignment is the human-facing version of what vepo's deltas do implicitly. GitButler now offers a choice between shared-directory lanes and isolated worktrees, which matches vepo's Direct Mode vs. Virtual Checkout split. It has no structural merge and no ephemeral checkout. Worktrees are still full on-disk checkouts, though recycled ones are warm.

---

## 4. Sapling + EdenFS (Meta)

- `sl` is a Mercurial-heritage client that works on Git repos, with the Interactive Smartlog UI and stacks.
- **EdenFS** populates files lazily on access; **Mononoke** is the server.
- **Status [V]** ([README](https://github.com/facebook/sapling)): EdenFS and Mononoke are "used in production within Meta [but] not yet supported for external usage. OSS builds in GitHub Actions are available for unsupported experimentation."
- Releases are continuous (0.2.20261103, 2026-11-04). About 7.3k stars.
- No agent-specific features found. It is relevant as prior art for "virtual checkout" and "operations scale with files in use, not repo size."
- User sentiment is thin in 2026. Earlier HN discussion praised the smartlog and stacks UX, and complained that the scalable parts (EdenFS, Mononoke) aren't usable outside Meta [I, consistent with the README].

---

## 5. Pijul

- A patch-theory VCS: patches commute, merges are associative, and conflicts are first-class states.
- Still **1.0.0-beta.26 (2026-10-30)** on crates.io [V]. It has been in beta since January 2022 ([pijul.org](https://pijul.org/posts/2022-01-08-beta)).
- About 2.1k recent downloads [V]. No 2025–26 adoption signal or agent integration found.
- It matters as theoretical prior art: the "commuting ops + first-class conflicts" vocabulary in vepo's docs is Pijul's (and Darcs').

---

## 6. Mergiraf

**What it is.**
- A Rust, GPLv3 merge driver started by Antonin Delpeuch, with Ada Alakbarova as the main contributor.
- It tries a line merge first and falls back to Tree-sitter + GumTree tree matching.
- Commutative-parent declarations cover things like Rust struct fields and imports. About 33 languages. Works with git and jj. Has a `mergiraf review` step ([LWN, 2025-10-31](https://lwn.net/SubscriberLink/1042355/434ad706cc594276/); [mergiraf.org](https://mergiraf.org/)).
- Design stance: "err on the side of caution" and keep markers when a case looks suspicious.

**Numbers.**
- **Linux kernel:** of 7,415 merge commits that conflict under `ort`, Mergiraf fully resolved **428 (5.8%)**; "a much larger share was partially resolved" [V, LWN].
- **LastMerge study, 5,229 scenarios:** Mergiraf vs Spork: Mergiraf **290 aFP / 62 aFN**, Spork 150 / 107. Mergiraf is the more conservative of the two (more spurious conflicts, fewer missed real ones) ([arXiv 2507.19687](https://arxiv.org/html/2507.19687v1)) [V].
- **MergirafSemi paper (Aug 2026):** reported Mergiraf resolving 84.1% of scenarios conflict-free vs 80.0% for MergirafSemi, while noting that "Mergiraf often merges real conflicts without flagging them" ([arXiv 2608.11345](https://arxiv.org/pdf/2608.11345)) [S, numbers from a search snippet of the full text; the abstract has no numbers].

**User sentiment** (LWN comments).
- Praise: removes "tedium of trivial conflicts" (e.g., two patches adding the same `#include`).
- Skepticism: do the 428 match what humans chose? Line conflicts are "a useful signal for human review". C macros defeat parsing. "Some reader-reported success rates for C were not yet good enough."

**Open correctness bugs (Codeberg, all open as of 2026-12-10) [V]:**
- [#868](https://codeberg.org/mergiraf/mergiraf/issues/868) Python: unrelated edit turns a conflict into a silent wrong merge that misplaces an inserted argument
- [#853](https://codeberg.org/mergiraf/mergiraf/issues/853) TOML: silently duplicates tables (exit 0, invalid TOML)
- [#829](https://codeberg.org/mergiraf/mergiraf/issues/829) JS/TS: edit silently applied to the wrong object property
- [#805](https://codeberg.org/mergiraf/mergiraf/issues/805) YAML: drops one of two added key-value pairs
- [#769](https://codeberg.org/mergiraf/mergiraf/issues/769) TOML: delete/modify of a table merged into a *different* table (positional match)
- [#874](https://codeberg.org/mergiraf/mergiraf/issues/874) C#: structural merge can reorder fields
- [#869](https://codeberg.org/mergiraf/mergiraf/issues/869) Starlark: clean merge (exit 0) duplicates both sides' versions
- [#831](https://codeberg.org/mergiraf/mergiraf/issues/831) TS: both sides add a name to the same import, and both statements are kept
- [#825](https://codeberg.org/mergiraf/mergiraf/issues/825) "invented an invalid combination of code" around a renamed annotation parameter
- [#826](https://codeberg.org/mergiraf/mergiraf/issues/826): JSON5/JSONC requested; "63% of real-world conflicts in my dataset"

These are *exactly* the bug classes vepo's Tier-1 keyed ops (JSON/TOML/YAML key paths, imports, AddDecl) could hit [I].

---

## 7. Weave and the Ataraxy Labs stack

**Weave** ([README](https://raw.githubusercontent.com/Ataraxy-Labs/weave/main/README.md), [docs](https://ataraxy-labs.github.io/weave/docs.html)) [V]:
- Entity-level 3-way merge. It parses base, ours and theirs into entities (functions, classes, keys) matched by `file:type:name:parent` and also follows renames.
- 38 languages. Line-merge fallback for files over 1 MB, binaries, Vue/Svelte/ERB/Haskell.
- Ordering semantics are explicit:
  - Unordered only for declared sets (`weave-set` gitattribute, dicts, imports).
  - Same-point insertions into ordered containers conflict.
  - Two different decorators on one Python/TS function are refused.
- **MCP tools:** `weave_preview`, `weave_explain`, `weave_check` (leftover markers, lost or duplicated lines, cross-file breakage), `weave_land`, and `weave_patch`, which "extracts typed entity operations, or applies them to a drifted file as a three-way merge."
- Entity **claims** (Automerge CRDT) are advisory and appear only with `WEAVE_EXPERIMENTAL=1`.
- **Benchmarks (self-reported):**
  - Synthetic: 31/31 correct vs Mergiraf 28/31 vs git 17/31.
  - Real-world (first 500 merges × 5 repos, run 2026-09-01): **344 wins / 4,971 file merges, 86 regressions**. The previous run had 83 wins and 3 regressions; the change is attributed to "deliberate tightening". One baseline is diff3, not `git merge-file`.
  - The repo tagline claims "~95% reduction vs. line-based merge", which is inconsistent with the real-world numbers [I].
- **Fixed silent-merge bugs:** [#107](https://github.com/Ataraxy-Labs/weave/issues/107) same-named function added on both sides silently duplicated (exit 0) and [#166](https://github.com/Ataraxy-Labs/weave/issues/166) "hollow import" neither side wrote. Open: [#223](https://github.com/Ataraxy-Labs/weave/issues/223) JSON conflicted member loses its trailing comma.

**Rest of the stack [V, READMEs; claims self-described]:**
- **sem** (about 3.7k stars): "Semantic version control built on Git". Entity-level diff, blame and impact analysis in 28–32 languages, `--json`, MCP, "built for coding agents".
- **land**: "CI and merging for coding agents". It merges finished agent branches, runs only the tests that read changed functions on the merged result (in a microVM), and lets through only what passes. SDKs in 9 languages.
- **merge-laws**: Lean 4 proofs that different-entity edits never conflict, that clean results are always one side's version, and so on. A differential test found 20,000 random merges agreeing with weave 0.7.0. It explicitly does **not** prove renames or intra-entity merges.
- Also **inspect** (entity-level review) and **flint** (shared Rust build store across checkouts).

**User sentiment** ([HN 47241976](https://hn.jakechampion.name/item/47241976), 188 pts / 122 comments).
- Praise: "it worked a treat" merging upstream into an agent-modded install. "a lot of potential". An agent merge "take[s] multiple extra rounds" and wastes tokens, so this matters (vidarh).
- Criticism:
  - Agents can just resolve conflicts with an LLM (deckar01, ezoe).
  - Clean textual merges can still be semantically wrong, so "stricter conflicts might be safer" (orbisvicis).
  - C/C++ macros break tree-sitter parses (pfdietz).
  - Hash-based rename detection breaks on most refactors (gritzko).
  - Endorsements were private emails, and supporters "work for companies that sell AI tools".

**Assessment [I].** Weave plus sem/land/merge-laws is the most direct competitor to vepo's change layer, and it is *already agent-marketed*:
- It covers semantic diff and blame, entity merge, typed entity ops, merge laws, and test-gated landing.
- It lacks a local zero-checkout VFS, per-agent ephemeral projections, and a delta DAG with turn provenance.

vepo's COMPARISON.md lists Weave as "merge-only", which undersells it.

---

## 8. SemanticMerge (Plastic SCM / Unity Version Control)

- Standalone SemanticMerge was discontinued **2022-04-05**. The technology lives on inside Unity Version Control (renamed from Plastic SCM in 2023) ([forum](https://forum.plasticscm.com/topic/23356-ended-the-availability-of-standalone-semantic-merge/)) [S].
- Release notes say the semantic merge tool is the default for non-automatic code conflicts on macOS/Linux, and later Windows ([release notes](https://docs.unity.com/en-us/unity-version-control/release-notes/11/2026)) [S].
- Lesson [I]: a well-regarded semantic merge product did not survive as a standalone business. Merge quality alone has been a weak wedge.

---

## 9. Research structured merge (IntelliMerge, jDime, Spork, LastMerge, d3j)

See §11 for the numbers.
- IntelliMerge's headline results did not replicate well.
- Spork's contribution was formatting preservation, cutting formatting changes by an order of magnitude.
- LastMerge and Mergiraf show that generic Tree-sitter tools come within about 10% of language-specific ones and run about 10× faster.
- d3j (Mori & Hashimoto, [arXiv 2607.07987](https://arxiv.org/abs/2607.07987)) defines correctness as parsable plus "universal" (all and only each side's edits, formalized via pushouts). It reports that existing tools, *including git*, produce incorrect results in a 43,774-scenario Java study, "whereas our tool reports none."

That last result is a useful correctness definition for vepo's `compose()` [I].

---

## 10. Graphite and stacked diffs; Zed Delta

- **Graphite** was acquired by Cursor on 2025-12-19 and continues as a standalone product ([TechCrunch](https://techcrunch.com/2025/12/19/cursor-continues-acquisition-spree-with-graphite-deal)) [S].
- Its agent relevance is the *review/merge-queue* layer. As agents generate more code, the checkpoint moves to reviewing stacked diffs and controlling merges.
- Claims that GitHub will ship native stacked PRs in 2026 were unconfirmed [S].
- **Merget** (Dec 2026 directory listing) is a "semantic merge queue" for parallel agents: dependency mapping across open PRs, deterministic resolution of known conflict shapes, agent fallback ([everydev](https://www.everydev.ai/tools/merget)) [S, unverified].
- **Zed Delta / DeltaDB** ([intro](https://zed.dev/blog/introducing-delta), [DeltaDB](https://zed.dev/blog/introducing-deltadb)):
  - History is edit operations with stable identities, replicating "the conversation and the worktree together, in real time."
  - Works alongside git (commit and push as usual). Cloud runners. Claude Code harness.
  - Private beta 2026-08-12, then "public beta" 2026-09-16.
  - Conflict semantics are not published.
  - This competes with vepo's "turn provenance / O(1) rewind" story more than its merge story [I].

---

## 11. Evidence on semantic merge value

**How often do merges conflict?**
| Finding | Source |
|---|---|
| 16% of merges had textual conflicts, 1% build failures, 6% test failures (76% clean); **33% of conflicts are higher-order** (not textual) | Brun, Holmes, Ernst, Notkin, *Early Detection of Collaboration Conflicts and Risks*, IEEE TSE 2013 ([pdf](https://homes.cs.washington.edu/~mernst/pubs/vc-conflicts-tse2013.pdf)) [V, read from text] |
| Zimmermann: 23–47% of merges textually conflicted (4 projects) | cited in Brun 2013 / Apel 2011 [V] |
| "10–20% of merge attempts" conflict (2,731 Java projects) | Ghiotto et al., TSE 2020 ([ICSE JF](https://2019.icse-conferences.org/details/icse-2019-Journal-First-Paper/45/On-the-Nature-of-Merge-Conflicts-a-Study-of-2-731-Open-Source-Java-Projects-Hosted-)) [S, figure via citing papers] |
| **27.67%** of 107K simulated AI-agent PR merges conflict (336K conflict regions) | AgenticFlict, AIware 2026 ([arXiv 2604.03551](https://arxiv.org/abs/2604.03551)) [V] |

**How many conflicts does structure remove?**
| Finding | Source |
|---|---|
| Semistructured merge reduced conflicts in 60% of scenarios by 34±21%, but **increased** them in 26% of scenarios (by 109±170%) | Apel et al., ESEC/FSE 2011 ([pdf](https://www.se.cs.uni-saarland.de/publications/docs/FSE2011.pdf)) [V, read from text] |
| Structured merge: average 59% fewer reported conflicts than unstructured | Apel et al. 2012 (jDime), as cited in Cavalcanti et al. ASE 2019 ([pdf](https://www.se.cs.uni-saarland.de/publications/docs/CBS+19.pdf)) [V, read from text] |
| Semistructured (30K+ merges, 50 projects) significantly reduces false positives, with **no evidence of fewer false negatives**; the hybrid halves reported conflicts and has ≥8% fewer FNs | Cavalcanti, Borba, Accioly, OOPSLA 2017 [S, abstract via search] |
| Semi vs structured (40K+ scenarios, 500+ projects) disagree in 24% of conflicting scenarios; **structured has more false negatives** | Cavalcanti et al., ASE 2019 [V] |
| On 7,727 merges from 10 projects, using tests as the oracle, "structured merge strategies do cause more test failures, however, the increase is small"; combined strategies are best | Seibt et al., TSE 2022 ([pdf](https://www.se.cs.uni-saarland.de/publications/docs/SHC+22.pdf)) [V, abstract] |
| IntelliMerge claims 58.9% fewer conflicts than git; an independent replication found it fully resolved only **4%** of 2,001 scenarios and *increased* conflicting LOC in 30% | Shen et al. OOPSLA 2019; Ellis, Nadi, Dig ([arXiv 2112.10370](https://arxiv.org/abs/2112.10370)) [S] |
| Mergiraf fully resolved 428 / 7,415 (5.8%) of the kernel's conflicting merges | LWN 2025-10-31 [V] |
| Weave: 344 wins / 4,971 file merges, with 86 regressions (self-reported) | Weave README [V] |
| Generic vs language-specific structured tools disagree on about 10% of scenarios; Mergiraf has more aFP than Spork, LastMerge has 3× the aFN of jDime | LastMerge 2025 [V] |

**Can LLMs and agents just resolve conflicts instead?**
- Best models resolve **<60%** of 7,938 real conflict hunks correctly (Merge-Bench, Schesch & Ernst, [arXiv 2605.25890](https://arxiv.org/abs/2605.25890)) [V].
- Parallel agents' patches that pass alone but fail together: only 1 of 834 runs on mined real Django PR pairs, but 97% on constructed shared-helper tasks; telling the agent about the concurrent change recovered 82% ([arXiv 2609.25396](https://arxiv.org/abs/2609.25396), "constructed failure rates do not estimate how often these problems occur in practice") [V].

**Synthesis [I].**
1. Structure reliably converts *some* spurious textual conflicts into clean merges. On real histories, the fraction of conflicting merges that become fully clean is typically single-digit to low-double-digit percent (5.8% kernel; about 7% for Weave file merges; 4% for IntelliMerge in replication). Per-hunk and partial resolution is much higher.
2. Agent-parallel workloads plausibly skew toward the conflict shapes where structure wins most: appends at end of file, import additions, sibling JSON/TOML keys, doc vs body edits. vepo's own benchmark scenarios are all of this kind. **No independent study yet measures this skew.**
3. Every increase in structure trades false positives for false negatives. Silently wrong merges are documented in the issue trackers of both leading Tree-sitter mergers in 2026.
4. About a third of real conflicts are higher-order (build or test) and invisible to both text and AST merge. Speculative build and test of the composition is the only general defense. That is the Crystal / `land` / `jj run` / `vepo verify` family.

---

## 12. Accuracy check of `docs/COMPARISON.md`

| Claim in COMPARISON.md | Verdict | Correction / evidence |
|---|---|---|
| Change-layer tools (jj, GitButler, Pijul, Mergiraf, Weave) "still rely on physical checkouts or a single shared directory when running tests" | **Outdated** | jj `jj run` (v0.43, Jul 2026) runs commands in private per-revision working copies and propagates changes back. GitButler 0.23 manages linked worktrees with recycled warm build output. Ataraxy `land` runs tests on merged results in microVMs |
| jj: "Zero-Checkout Direct Edits: No (working copy is a commit)" | **Outdated** | `jj file edit` / `jj file delete` (v0.46) edit any revision without the working copy. `jj file search` greps a revision. jj has no symbol-level ops |
| jj: "no ephemeral execution/sandbox layer" | **Half right** | Ephemeral execution exists (`jj run`). Sandboxing and isolation do not |
| jj: "Warm Build Cache: No (like worktrees)" | **Partly outdated** | `jj run` reuses working copies and keeps artifacts unless `--clean` [S, man page] |
| jj: "First-class conflicts (line-based, non-blocking)" | **Undersells jj** | Conflicts are an N-sided tree algebra with cancellation and simplification across rebases. File-content merging is hunk-level, but Mergiraf and Weave plug in as merge tools (Mergiraf built in since 0.27). vepo's "algebraic composition + first-class conflicts" is not unique; jj had it first |
| jj spawn "~10–100 ms (workspaces)" | **Unsupported** | `jj workspace add` writes a full working copy, so cost scales with repo size. Give a measured number or a range tied to repo size |
| jj "Relies on … line-based diffs" | OK-ish | True by default. Ignores the merge-tool plug-in point |
| GitButler: "Cannot run parallel conflicting builds/tests simultaneously because all lanes share one physical working directory"; "agents share 1 dir" | **Outdated (since 2026-10-27)** | 0.23.0 added linked worktrees for "full code isolation". Lanes and worktrees mix, and changes move between them |
| GitButler "Hunk-level routing (not AST)" | Accurate | Add: hunk dependency locks; no structural merge |
| GitButler "Spawn: Instant, Disk: None" | Accurate for lanes only | Worktree mode costs a checkout, mitigated by `worktree recycle` |
| Pijul "Not Git-compatible, text-level, no virtual checkout" | Accurate | Add: still 1.0 beta (beta.26, Oct 2026); negligible adoption |
| Pijul "Spawn: Fast, Disk: Medium" | Unsupported / N/A | Pijul has no multi-working-copy agent story; these cells are guesses |
| EdenFS + Sapling: "Git-compatible (Sapling)", "Handles 10M+ file monorepos effortlessly" | **Misleading for readers** | True inside Meta, but EdenFS and Mononoke are "not yet supported for external usage" (README). The `sl` client alone does not give the virtual mount |
| Mergiraf/Weave: "Merge-only — does not solve checkout, warm cache, or isolated execution" | **Outdated for Weave's stack** | Weave ships typed entity ops (`weave_patch`), MCP preview/check/land, and `land` (merge + affected-test CI in a microVM). Ataraxy's `flint` targets shared build stores. Mergiraf is merge-only (accurate) |
| Weave "has MCP entity claims" / "entity-level CRDT claims" | **Needs qualifier** | Claims are advisory and gated behind `WEAVE_EXPERIMENTAL=1`. The default MCP surface is preview/explain/check/land/patch |
| "Almost every existing tool … solves only one half" | **Weakening** | jj (`jj run`, `jj file edit`) and the Ataraxy stack (sem+weave+land) each now span both halves to some degree, though neither has vepo's zero-checkout projection plus OS sandbox |
| Benchmark "Parallel Merge Conflicts (3 scenarios)": vepo 0/3 vs git 2/3 | **Unfair baseline** | Compares only to line-based git. All 3 scenarios (doc vs body, same-point appends, sibling JSON keys) are textbook cases that Mergiraf and/or Weave target. Weave's synthetic suite covers them [I: likely 3/3 clean for Weave; not run]. Add `git + mergiraf`, `git + weave`, and `jj + mergiraf` columns, plus *negative* scenarios that must conflict |
| Matrix omits sem/land, Zed Delta, `jj run` | **Gap** | Add rows; Ataraxy is the closest competitor |

---

## 13. What this means for vepo

1. **Interoperate with jj and GitButler; don't compete with them as a VCS [I].** jj (about 33k stars, monthly releases) and GitButler (about 22k stars, VC-backed) own the "better VCS for humans + agents" slot. vepo's pitch should be "a change and execution substrate *underneath* these", not a replacement. Concretely:
   - Export deltas as jj changes (or via git plumbing into a colocated jj repo), preserving vepo's conflict records as jj conflict commits where possible.
   - Expose `vepo compose` as a **jj merge tool and git merge driver** (`jj resolve --tool vepo`), as Mergiraf and Weave do. This is the lowest-friction adoption path.
   - Offer a `jj run`-compatible backend: vepo's overlay or warm-skeleton projectors are a faster, sandboxed implementation of exactly what `jj run` does.
   - For GitButler users, vepo slots could serve as the "isolated worktree" lane, with deltas mapped to hunk assignments.
2. **Reposition the moat.** The moat is not "AST merge" (commodity: Mergiraf, Weave, sem, all free) and not "first-class conflicts" (jj, Pijul). It is the **closed loop**: zero-checkout authoring → O(1) compose → ms-scale sandboxed projection → `vepo verify` test-gating, entirely local. Brun's 33% higher-order conflicts and the "passes alone, fails together" results support this framing. `verify` is the feature that matters; AST composition is an optimization that cuts the number of conflicts verify has to see.
3. **Treat AST composition as a risk surface.**
   - vepo's Tier-1 ops are commutative `AddDecl`/`RemoveDecl`, import merging, `JsonSetKey`, and order-insensitive collections. These map one-to-one onto the open Mergiraf bugs (duplicate tables/imports, wrong-property edits, dropped YAML keys, field reordering) and the fixed Weave bugs (silently duplicated same-named functions, hollow imports).
   - Recommendations:
     - Make "compose produced a clean result" **never imply** "land it" without `verify`, or at least a parse and re-lift round-trip check.
     - Adopt d3j's correctness criteria (parsable + universal: all and only each side's edits) as property tests on `compose()`.
     - Add a negative-scenario suite: same-name decl added by both sides, decorator order, Python module-level side effects, duplicate TOML tables, same-point insertions into ordered lists. Weave's README documents a good set of must-conflict rules (decorators, ordered containers).
     - Consider a Lean or property-based "merge laws" spec like Ataraxy's `merge-laws`. The claim "algebraic composition" invites exactly that scrutiny.
     - Default to Mergiraf's conservative stance (conflict when suspicious), and provide a `vepo review`-style diff of structurally resolved hunks versus what git would have produced.
4. **Fix the comparison doc and benchmark** before external readers do. Update the jj and GitButler rows (Dec 2026 features), add Ataraxy (sem/weave/land) and Zed Delta, and add Mergiraf/Weave/jj baselines to `scripts/compare.py`. The current "0/3 vs 2/3 vs git" result will be read as cherry-picked by anyone who knows Mergiraf exists. That is the most likely HN critique [I].
5. **Agent ergonomics are the real battleground.** Recurring complaints across jj and GitButler:
   - agents fall back to git;
   - hooks mis-route changes;
   - stale workspaces;
   - an agent `rm -rf .jj`.

   Even a better data model loses if agents misuse it. vepo's MCP-first surface is an advantage *if* it prevents raw-git fallback (e.g., a git guard like agent-jj's) and keeps destructive operations impossible inside projections.

---

## Sources (primary unless marked)

- jj releases (GitHub API, v0.37–v0.48): https://github.com/jj-vcs/jj/releases
- jj conflicts design: http://docs.jj-vcs.dev/latest/technical/conflicts/ ; jj run design: https://jj-vcs.github.io/jj/latest/design/run
- jj agent posts: https://alpha-insights.pages.dev/posts/parallel-claude-code-with-jujutsu ; https://geirsson-com.pages.dev/jj-workspaces ; https://pauladamsmith.com/blog/2026/02/introducing-jjq-a-local-merge-queue-for-jj.html ; https://wavect.io/blog/git-worktrees-vs-jujutsu-ai-coding-agents/ [S] ; https://medium.com/@shrmtv/git-wasnt-designed-for-agents-7a5aaa11698f [S]
- jj discussion: https://lwn.net/Articles/1096096/ ; https://hn.nuxt.dev/item/44093334 ; https://hn.svelte.dev/item/45083952
- jj tooling: https://github.com/jarvvski/wsg ; https://github.com/msmorgan/jj-workflow ; https://docs.rs/crate/agent-jj/0.5.1
- GitButler releases (GitHub API, 0.22–0.23.5): https://github.com/gitbutlerapp/gitbutler/releases ; docs: https://docs.gitbutler.com/ai-agents/parallel-agents ; https://docs.gitbutler.com/features/ai-integration/claude-code-hooks ; blog: https://blog.gitbutler.com/parallel-claude-code ; https://trigger.dev/blog/parallel-agents-gitbutler ; https://a16z.com/announcement/investing-in-gitbutler/ [S] ; issue #13297 (via https://www.goodfirstissue.org/gitbutlerapp/gitbutler/issues/13297) [S]
- Sapling README: https://github.com/facebook/sapling
- Pijul: https://crates.io/crates/pijul ; https://pijul.org/posts/2022-01-08-beta
- Mergiraf: https://mergiraf.org/ ; https://lwn.net/SubscriberLink/1042355/434ad706cc594276/ ; issues https://codeberg.org/mergiraf/mergiraf/issues (#868, #853, #829, #805, #769, #874, #869, #831, #825, #826)
- Weave / Ataraxy: https://github.com/Ataraxy-Labs/weave ; https://ataraxy-labs.github.io/weave/docs.html ; https://github.com/Ataraxy-Labs/sem ; https://github.com/Ataraxy-Labs/land-sdk ; https://github.com/Ataraxy-Labs/merge-laws ; HN thread https://hn.jakechampion.name/item/47241976 ; issues #107, #166, #223
- SemanticMerge: https://forum.plasticscm.com/topic/23356-ended-the-availability-of-standalone-semantic-merge/ [S] ; https://docs.unity.com/en-us/unity-version-control/release-notes/11/2026 [S]
- Graphite/Cursor: https://techcrunch.com/2025/12/19/cursor-continues-acquisition-spree-with-graphite-deal [S] ; Merget: https://www.everydev.ai/tools/merget [S]
- Zed Delta: https://zed.dev/blog/introducing-delta ; https://zed.dev/blog/introducing-deltadb
- Papers: Brun et al. TSE 2013 https://homes.cs.washington.edu/~mernst/pubs/vc-conflicts-tse2013.pdf ; Apel et al. FSE 2011 https://www.se.cs.uni-saarland.de/publications/docs/FSE2011.pdf ; Cavalcanti et al. ASE 2019 https://www.se.cs.uni-saarland.de/publications/docs/CBS+19.pdf ; Seibt et al. TSE 2022 https://www.se.cs.uni-saarland.de/publications/docs/SHC+22.pdf ; LastMerge https://arxiv.org/html/2507.19687v1 ; MergirafSemi https://arxiv.org/abs/2608.11345 ; d3j https://arxiv.org/abs/2607.07987 ; IntelliMerge replication https://arxiv.org/abs/2112.10370 ; Spork https://arxiv.org/abs/2202.05329 ; Merge-Bench https://arxiv.org/abs/2605.25890 ; AgenticFlict https://arxiv.org/abs/2604.03551 ; Passes Alone, Fails Together https://arxiv.org/abs/2609.25396
