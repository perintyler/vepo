# Synthesize an entire family of watch predicates

Run in the Vepo Slot with Python 3.13. Only pinned Rust projections under crates are read. The generator prints a report by default. With --rust it writes standalone Rust 2021 to stdout and the report to stderr. It never installs or runs the result.

```sh
python3.13 -B research/possibility/watch_family.py
python3.13 -B research/possibility/watch_family.py --older
python3.13 -B research/possibility/watch_family.py --rust
```

## Policy and cost

The generated watch function accepts a byte slice and an 85-bit unsigned mask. It returns a Boolean and a count. Bit zero accepts the empty string. For zero-based name i in NAMES, bits 4i+1 through 4i+4 test the whole string, first field in a multi-field path, last in a multi-field path and any interior field. Split on ASCII slash and retain empty fields. Accept the disjunction. For each nonempty slash-free name x, the strings x, x/, /x and /x/ isolate the four bits. Together with the empty string, they distinguish all 2^85 policies. Every test is necessary to separate the all-enabled policy from one missing just that event, in the sense that a singleton witness per event is required.

Masks from inspection of the two pinned revisions in visit_route.py follow. The marker helper checks ten whole names and the exchange directory as a first field. Applying it to the first field extends all ten to first. The newer split_plane checks nine names in every position and tmp and log in the first or whole position, in addition to markers and empty. These correspondences apply on UTF-8 strings with normal returns.

| Filter | Mask |
| --- | --- |
| Both earlier CLI filters and newer lease | 0x66662222622223 |
| Newer mount | 0x666666666667 |
| Newer split_plane | 0x67ffffffffe2222622223 |

The two profiles count nonoverlapping double-quoted runs of 1 through 192 letters, digits or _./- in the ASCII regex in corpus. These include comments and fragments. Each revision uses the same policy vocabulary. This is a source-derived workload, with no deployment or timing inference.

Use a fixed left-to-right field loop stopping on a hit. For each policy use one deterministic byte decision tree per role and length with exact membership on every byte string of that length. Only single-byte queries within these trees count. Splitting, length, policy dispatch, edges, code size and machine effects are excluded. Unrestricted Rust programs have a different cost model.

## Certificates

1. Every occurrence reaches its bucket exactly when the mask disables its earlier matches. The union of those bits and the local enables determines that bucket's sample and dictionary. Tree choices cannot change later reachability. Add their optima. Weight a factor row by two raised to the number of bits outside its scope to sum costs over the entire family. Empty dictionaries cost zero.
2. Every accepted key costs at least its length. An unread byte could be replaced by a non-ASCII byte. Negatives require a probe while compatible keys remain. Minimize the cost through three negative probes over the shared first position and a separate second position per first byte. Each survivor after two probes needs a third. This lower bound may be loose. The proposed trees must meet each bound or the program fails. A structural check follows all dictionary-compatible branches with distinct unread positions down to full keys. Omitted byte labels reject. Rust interns these checked subtrees bottom-up with index zero reserved for acceptance.
3. At fixed local dictionary, sum profiles to test for a common optimum. Positive regret on any profile precludes equality of the aggregate cost with the sum of individual optima. A strict pooled lower bound gap rules out sharing once individual bounds are attained. The chosen strategies realize every individual bound. All nonlocal hints are raw bit positions. Test increasing subset size within each scope. Outside bits cannot help because all their assignments can be held constant. If the union uses one more bit than the largest local minimum, refute each minimum subset of that group on the other groups. The checker abstains on larger unresolved gaps.
4. At most 200000 factor rows and 40 million charges per named work counter. Use only these trusted inputs. A single path with many distinct earlier matches can force exponential scope. Four equally weighted negatives each differing at a distinct position from a single four-byte key need 10 probes versus the lower bound of 9. Pairwise tree compatibility can also fail to extend to triples. See test_watch_family.py.

| Profile | Rows | Max scope | Trees before interning | Minimum extra positions | split_plane probes |
| --- | ---: | ---: | ---: | --- | ---: |
| Earlier | 3944 | 11 | 115 | 50 | 19452 |
| Newer | 5970 | 11 | 125 | 42, 50, 52, 70 | 29242 |

On the newer profile a forward byte trie under the same dispatch uses 30012 probes. Greedy rejection ties the optimum on split_plane. The certificate covers every mask. This combines [variability-aware testing](https://www.cs.cmu.edu/~ckaestne/pdf/tmp/FOSD12_testing.pdf), [factor decomposition](https://ics.uci.edu/~csp/R48a.pdf) and [optimal tree search](https://arxiv.org/abs/2007.12652) in a restricted setting.
