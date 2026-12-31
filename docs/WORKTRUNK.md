# Using `vepo` with Worktrunk (`wt`)

There are two zero-friction ways to pair `vepo` with Worktrunk:

## Option A — Keep Native `wt`, Add `vepo`'s Semantic Merge Driver

Get AST-level conflict-free merges inside `wt merge` (and standard `git merge` / `jj`) without changing your Worktrunk workflow:

```bash
git config merge.vepo.name "vepo semantic merge driver"
git config merge.vepo.driver "vepo merge-driver %O %A %B %P"
echo '* merge=vepo' >> .gitattributes
```

`vepo setup merge-driver` sets the same driver for the current repository (`--global` for all of them). It lists the supported file extensions in `.git/info/attributes` and leaves `.gitattributes` alone.

*(Also works as a `jj` merge tool via `vepo merge-driver $base $left $right $path --output $output`.)*

## Option B — Drop-In `vepo-wt` Powered by Warm `vepo slot`s

[`scripts/vepo-wt`](../scripts/vepo-wt) translates Worktrunk's core commands onto `vepo slot`:

```bash
export PATH="$PWD/scripts:$PATH"   # the generated `wt` function calls `vepo-wt` by name
eval "$(vepo-wt config shell init)"

wt switch -c feat-auth                       # Creates warm slot & cd's into it
wt switch -x codex -c feat-api -- "Add API"  # Runs agent in warm slot, captures & releases on exit
wt list                                      # Shows Deltas & conflict radar (`vepo status`)
wt merge feat-api                            # Captures slot, rebases onto HEAD, lands --delete
wt remove feat-auth                          # Releases slot & drops Delta
```
