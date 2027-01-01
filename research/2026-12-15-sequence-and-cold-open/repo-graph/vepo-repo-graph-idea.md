# The repository as one content-addressed graph · 15 December 2026

**Status.** An idea from a planning discussion on 15 December 2026. It is not a design. Nothing here has been built or measured, except the existing search and memory figures it cites. Code claims were checked by reading `main` at `da5f17b`; anything not checked is marked.

## The idea

Ingest the whole Git history into the same graph that holds Deltas, keyed by tree and blob hash, so vepo holds every version of the repository and all unfinished work in one content-addressed structure. History is recorded in the store and the graph, never as directories: a Slot per commit is infeasible on a large repository (the kernel has over a million commits).

Keys must be tree and blob hashes, not commit ids. The motivating example, as reported in the discussion and not re-checked here: on 15 December, 85 commits on `main` were rewritten with new ids while every tree stayed identical.

## Verdict on priority

This extends a strength. It does not fix a failure.

| Current problem, in rank order | Effect of this idea |
|---|---|
| 1. The run loop is at parity with Git | None |
| 2. A cold complete directory costs time proportional to the repository | None |
| 3. Slot fidelity bugs | None |
| Resident cost: about 1.05 GB idle lease memory per kernel worker with search prewarm, 36 MB without; one index per base commit | Addresses directly |
| Everyday Git questions (`log -S`, blame, history) | Addresses partly |
| Search speed | Already a win, see below |

Search today, from `docs/BENCHMARKS.md`: on the kernel on macOS, repeat queries take 55 ms (literal) and 95 ms (regex) against ripgrep's 2.50 s, which is 26–45× faster. On Linux there are two sources. The published table in `docs/BENCHMARKS.md` (Linux VM) shows 1.8× on a first literal query and 12.6× on a repeat literal (46 against 576 ms). A separate cloud run, in `docs/benchmarks/2026-12-14-cloud-linux/summary.md` on the unmerged branch `bench/cloud-linux-2026-12-14`, shows 5.4× on a warm literal query (84 against 449 ms) and 2.4× on a warm regex (181 against 440 ms); that run is where the discussion's 2–5× figure came from. The losses are the cold first regex on the kernel on Linux (1.08 s against 0.75 s) and small repositories at the millisecond scale.

The case for the idea rests on three things: new capability (search across many versions, cheap assumption replay), lower resident cost, and proving the content-keyed pattern on search before attempting it on builds.

## How it reframes search

With every version in one graph, a grep is two independent questions:

1. **Which pieces of content match the pattern?** This depends only on immutable content, so it never needs computing twice.
2. **Which of those pieces are in the version being asked about?** This is a membership question on the graph, with no text scanning.

ripgrep and `git grep` fuse the two and re-answer the first for every file on every query.

What follows:

- **Cost follows the change, not the repository size.** Directories are nodes in the same Merkle graph, so results can be cached per pattern and subtree, and only the path from the root to a change is recomputed.
- **Searching a hundred near-identical versions costs about the same as one.**
- **Questions about time become lookups.** "When did this string disappear" and "which lines of work still contain it" are graph queries. `git log -S` scans history to answer the first.
- **Searches can stand.** A stored predicate is checked once against each new blob entering the graph, so an agent that confirmed "no callers of `oldApi`" is told when one appears. This is the interface spec's Assumption replay, made cheap (`docs/INTERFACE_SPEC.md` §4.3 on `origin/feat/interface-v1`: complete zero-match literal searches are recorded and replayed against later candidates). The spec's second release guarantee, "no incomplete search can establish absence", still applies: a standing search is only as good as the completeness of the index behind it.

## Why it fits the premise

A person searches occasionally, for something new, in one tree, so existing tools optimized raw scan speed. Agents search constantly, repeat the same symbols as each other, and do so across many near-identical versions. That workload rewards reuse over scan speed.

## What the code does today

In `crates/vepo-direct/src/lib.rs`:

- The trigram index file is named after the first 16 hex characters of the base commit id (`trigram_index_path`, line 823). The symbol index is keyed the same way (`symbol_index_path`, line 827). A new base commit means a new index file.
- The index already stores a blob id per file (the `blob_oids` table, layout comment at line 968).
- A new index can be derived from the first parent's index when at most 256 files differ (`build_or_load_trigram_index`, line 1872; `build_vtr6_incremental`, line 1539). Otherwise it is a cold build.

Inference, not tested: when history is rewritten with identical trees, the parents also have new ids, so no parent index is found and the incremental path does not apply. Keying by tree hash would make that case a cache hit.

## Other uses of a full-history graph

- **Seed tree placement.** Choosing which base trees to keep materialized becomes a placement problem on the commit graph: pick a few seed trees so that likely requests (branch tips, tags, recent commits) are a small diff from one.
- **History and blame that include unfinished work.**
- **Build and test verdicts keyed by content**, which carry across commits and make bisecting cheap.

## The general pattern

"Compute once per piece of content, select per version." Grep is the simplest case, because a file's matches depend only on that file. Symbols and parse results are the next step. Builds and tests are the hard case, since their inputs span files. Search is the proving ground.

## Hard parts

- **Near-duplicate content. This is the main open design question.** A one-line edit makes a whole new blob, so indexing each blob version separately repeats almost everything. The unit probably has to be smaller than a file: chunks, or unique lines, since grep is line-oriented.
- **Content outside the graph:** build output, ignored files, installed dependencies.
- **Small repositories,** where a scan already takes milliseconds.
- **New patterns** still need candidate content checked the first time.
- **Shallow clones** have no history.
- **Index size and build time on large histories.** Ingestion has to be lazy or windowed.

## Prior art

From recollection, not verified for this note: large hosted code search engines deduplicate and index by content, and build systems such as Bazel key actions by input content. What would be new is doing it locally and over unfinished work.

## Agreed scope and first checks

Start with live Deltas. Treat full history as the extension. Scope the first step as re-keying the existing index from base commit to content, with a measurable acceptance test.

Cheap first checks, none run yet:

1. **Search correctness on `main`.** Confirm whether two misses reported on an older build still reproduce (`research/07-performance-and-ux-review.md`, finding 3): `[abc]at` missing a file containing `cat`, and a literal missing a token in a 2.25 MB file. From code reading only, `main` now has an indexable-size limit of 16 MiB (line 74), an unindexed-file list that is always unioned into results (line 975) and a character-class test (line 5492), which suggests both were addressed. Neither was run.
2. **Seed coverage.** On a full-history clone, count files differing between HEAD and each tag, each branch tip and each of the last 1,000 commits, to learn how many seed trees cover real requests.
3. **Baseline.** Time `git log -S` on full kernel history. An index has to beat it.

Any "search across N versions" claim needs its baselines defined up front, because Git has no direct equivalent: `git grep` over N revisions, and ripgrep over N worktrees.
