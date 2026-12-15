# Combining parallel changes

A read-only sample of three local stores found zero multi-parent Deltas among 1,316, 556 and 71 retained child IDs in their parent tables. This measures surviving history only. Garbage collection, fast-forward composition and Git-only activity limit what it can say about real adoption. No private file contents, branch names or store dumps are included.

The developer delegates integration decisions to agents. Vepo already has a repository-scoped Git merge driver, a native composer and a verification tool. The Codex session summary pointed to diff and land, and the MCP Delta list omitted the base that determines compatibility. The first change therefore surfaces a preview from those agent entry points. It leaves Git configuration alone.

## Reproduction

Run the following against a local build.

```sh
python3 scripts/merge_replay_bench.py --vepo target/debug/vepo --controlled
python3 scripts/merge_replay_bench.py --vepo target/debug/vepo --history
```

On the controlled matrix, Vepo reproduced all 14 compatible outputs and reported both intended conflicts, with symmetric results. Git merge-file reproduced 2 compatible outputs and Mergiraf 13. These cases deliberately stress adjacent edits.

The default historical replay at psf/requests commit 76dfda3dbbe33933fa68700320ad889a3b97aa6a contained 55 Python cases. Git reproduced 54 merge results and Vepo and Mergiraf each reproduced 55. Vepo had no additional conflicts or order mismatches on this sample. Exact bytes do not establish semantic correctness. Test the combined candidate before publication.

For follow-up, measure preview attempts, conflicts, verification results and subsequent publication in the separate local event workstream. Compare by eligible same-base sessions, excluding projects with only one line of work. Keep Git driver setup opt-in.
