# Quick checks: notes

Run on `vepo-bench`, 15 December 2026, about 09:52–10:05 UTC, after the concurrent-build run was saved.

## 1. Search correctness (`search_check.py`, `classify_disagreements.py`)

- vepo 0.1.0 (da5f17b, clean) against ripgrep 14.1.0. 62 patterns, each run with `vepo grep chk <pattern>
  --max 10000000` before an index file existed ("cold") and after the background index build had finished
  ("warm", one `.tri` file present), on a synthetic repository (344 tracked files) and on ripgrep's own source
  (213 tracked files). rg was given exactly the tracked files. Compared: set of matching files and set of
  path:line pairs. Raw: `results/search1.log`, `results/synthetic.json`, `results/ripgrep.json`,
  `results/planted.json`, `results/classify.log`.
- Whether the warm pass actually took the indexed code path was not instrumented; only the presence of the
  index file was checked.
- The synthetic vocabulary has no `a` and no `t`, so `[abc]at` can only match planted lines.
- In `classify.log`, the "rg-only" lines under `HomebrewFormula/` are an artefact of that script: the tracked
  path is a symlink to a directory, which rg follows when it is named on the command line.

## 2. Distance between versions (`git_distance.py`, `clones.sh`)

- Bare blobless clones (`git clone --filter=blob:none --bare`). vuejs/core cloned in 1 s, torvalds/linux in
  1 min 41 s (2.1 GB). Counts are `git diff-tree -r --name-only --no-renames A B | wc -l`, trees only.
- Raw: `results/vue-distance.json`, `results/linux-distance.json` (the per-commit counts are in
  `first_parent.counts`, index 0 = HEAD~1).
- "Nearest pre-built tree every K commits" keeps a tree at HEAD, HEAD~K, HEAD~2K, ... on the first-parent chain
  and takes the smaller of the two neighbouring distances for each commit.
- Vue's 30 most recent tags are a mix of two branches: `v3.5.x` on `main` (ancestors of HEAD) and `v3.6.0-rc/beta`
  on another branch (2,000+ commits not in HEAD).
