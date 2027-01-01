# Distinct routes behind ambiguous minimum runs

Given an exact RESIDUAL machine, add a signed integer toll to every transition of each original edge. Keep all original paths attaining the global minimum. Distinguish paths by their vertex sequences on the simple DAG. Separate runs of the machine can describe the same path.

## Determinization and selection

Compute remaining minimum costs by reverse dynamic programming. Keep a transition precisely if its weight plus the next remaining cost equals the current remaining cost. Telescoping proves that starting at the source and using only such transitions gives exactly the optimal runs. Each state of this machine has a completing suffix. Summing counts here counts runs.

Apply the [Rabin–Scott subset construction](https://www.cs.cmu.edu/~cdm/resources/RabinScott1959.pdf) along original edges. Start with the unique initial state. A subset goes to the union of all tight successors for that edge, skipping empty sets. By induction the subset stores exactly the possible states of optimal runs after the chosen prefix. At any vertex of width k this requires at most 2^k−1 live subsets. The implementation raises on subset budget exhaustion.

Sweep backwards merging subsets at each vertex with identical sorted lists of next vertices and successor classes. Induction on remaining height equates precisely equal continuation languages. Unequal languages have a distinguishing suffix, hence this is minimum live deterministic width. Count paths by adding child counts, since outgoing choices now have distinct next vertices. The zero-based selector skips these blocks in increasing vertex order. This gives each minimizing route exactly once.

## Sharp even on a linear-size touch graph

Use k consecutive diamonds. At diamond i choose to touch file i or skip it. After their common endpoint choose one file j to touch, then stop. Subdivide alternatives so edges are unique. A prefix skipping S has cost zero on exactly the suffixes j in S. Thus every nonempty subset is reachable with a different live language. Singleton omissions also force k different states even with nondeterminism on tight edges, since combining a different singleton's prefix with the accepting suffix would be wrong.

At the final choice the k singleton omissions generate every nonempty S by taking their minimum over S. The all-touched prefix has constant residual one, given by shifting the all-skipped row. After t<k diamonds only the final chosen file can repeat an earlier touch. Use the all-touched-so-far prefix plus one prefix for each single omission so far, hence t+1≤k representatives. For any set of omissions take the minimum of their single-omission rows. All later touches among themselves contribute the same suffix-only term. Internal diamond branches inherit these bounds by restriction and the final branches have a unique suffix. This gives exact score width k in the actual-prefix model. Sol unrank273 independently gave the exponential first-stage variant.

## Checks and replay

Run python3.13 -B -m unittest test_distinct. For 256 small DAGs at zero and seeded signed tolls, 6,516 explicit route checks confirmed the minimizers, order and minimal widths. Run counts overstated route counts on 186 of 512 queries. The sharp family met its width bound through k=8, where 126,336 cheapest runs encode 1,024 distinct paths and the final choice has 255 live classes.

On 264 Git modes the selector agreed with explicit traversal across 21,384 paths. Replayed first and last minimizing paths in each mode from the pinned 469-commit history with 575 scripts. All eight had identical composed guard plans to the first-parent reference and identical final trees under serial index execution. Recomputed work and weighted span were in the certified Pareto list.

| Mode | Minimum | Cheapest runs | Distinct | First and last job counts | Work | Span |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 16310 | 2424 | 144 | 198, 191 | 5790 | 4762 |
| 1 | 16631 | 72 | 72 | 200, 194 | 5764 | 4790 |
| 2 | 16825 | 144 | 144 | 197, 190 | 5768 | 4782 |
| 3 | 16973 | 3456 | 3456 | 206, 198 | 5816 | 4752 |

At zero toll every minimized mode has only one live deterministic state per retained vertex. The worst case need not occur in a given history. Counts are per mode and may not be added without checking overlap. Next remove the prior frontier filter and test whether full history optimization remains tractable.

Sun Dec 20 03:42:59 UTC 2026 parent e20239e562e78dd9a00116621383c1ffc2f7fca2552b34ed547efb32bb2dbb19 new fce7bb597de2b45c2a2cbb40302388f300caaa4f3d3e47d3c2c580c77c9925b0 op 3566. Clean CLI MCP 2bb27f6. Verified 742 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 762 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol unrank273 supplied a sharp variant. panel.py reads 264, source.py and pinned Git objects. Next prune the unrestricted histories.

Evidence manifest SHA-256 55e15664392c3ca87c066dd4a2c2e6ef34525f6a58bc93180b5f208a2f2eb391.
