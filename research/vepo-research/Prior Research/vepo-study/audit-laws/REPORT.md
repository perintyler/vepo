# Independent audit of Vepo composition laws

Public `compose` can change its result when given an exact duplicate of one input or a distinct ancestor of one input. The core planner removes either redundant input, while direct repair still sees it. The control also reproduces binary nonassociativity with every construction and measured join conflict-free. In the restricted disjoint-writer fragment, all eighteen flat and bracketed compositions projected the expected typed trees.

## Held-out counterexample to input-list normalization

The Git base of `config.ts` is `const settings={east:1,west:2};`. One Delta changes `east` to `3` and adds an unrelated note in a subsequent revision. An independent Delta changes `west` to `4`. Call the resulting heads L and R, and use L₀ for the intermediate left revision before the note. Neither head is an ancestor of the other, and they have no common Delta ancestor. L₀ and L contain identical edits to `config.ts`.

| Exact inputs | Conflicts on output | Projected declaration |
| --- | --- | --- |
| L, R | None | `const settings={east:3,west:4};` |
| L, R, L | `decl:settings#body` | `const settings={east:1,west:2};` |
| L, R, L₀ | `decl:settings#body` | `const settings={east:1,west:2};` |

Each conflicted result records only L and R as sides. The core store planner consistently reduces the exact lists to the antichain [L, R] and detects the same declaration conflict. With two original touching inputs, direct repair reconciles the separate object properties with its two-side CST merge. With three original touching inputs, direct repair sees three side strings. Line merge cannot reconcile the differing replacements of the same line, and the CST branch requires exactly two side strings. The repair configuration disables external merge.

An optimization can share the core antichain plan across these cases. It must preserve the original touching input list with multiplicity for repair, and preserve original total arity for the binary-only line preference. Computing just the distinct maximal IDs or the set of distinct side payloads would discard relevant information in this fixture. This also limits use of the pilot's single-writer condition to a check over original input occurrences whenever the claim is about the public command.

## Clean binary nonassociativity

Construct independent nodes H, M and K with values `amber`, `base` and `indigo` at `coordinate.txt`, where `base` is the Git value. Join H and M to make A. On a fork of K, revert the coordinate to Git and add a separate note. Join this fork with H, then revert the resulting coordinate to Git to make B. On a fork of M, make two auxiliary edits before joining with K to make C. Every join during setup is clean, including the one used to produce B.

An independent breadth-first traversal over the stored parent edges recovers the following comparison nodes from the observed graph. Distances are sums of shortest path lengths in parent edges.

| Input pair | Chosen comparison node | Distance sum | Result at `coordinate.txt` |
| --- | --- | --- | --- |
| A, B | H | 3 | `base` |
| B, C | K | 5 | `base` |
| (A ⋆ B), C | M | 5 | `indigo` |
| A, (B ⋆ C) | H | 4 | `base` |

Both outer comparisons select strictly smaller sums than the other available common ancestor. The two final joins produce different source bytes with empty conflict sets. The result extends the pilot witness to a fixture whose construction requires only clean joins and ordinary edits.

## Restricted positive result

Fix a readable Git base and a set of clean inputs with no moves. At each grouping, require that at most one original input occurrence touches each path, the selected comparison node has no operations at the paths in play, and the namespace is valid with the relevant leaves and prefixes. Under these conditions the core path reducer copies the writer's ordered non-move operation sequence. No path reaches the multiple-writer repair passes. The same Git leaf and ordered operations project to the same typed leaf under fixed interpreter and payload availability. Induction across valid groupings gives source equality from independently projecting the touched paths and retaining unchanged base leaves. This certificate concerns typed source. Parent edges, provenance, and ancestry for future composition still depend on the chosen grouping.

The independent fixture starts three edits from a common operation-empty Delta. The authors edit an executable file, delete a symlink, and add a file in an existing directory, respectively. The oracle combines independent single-writer tree differences against Git. All six permutations match it for flat composition and both binary bracketings. The checker compares each full recursive Git tree, including path presence, blob IDs, executable modes, and an untouched surviving symlink. The permutation cases verify this fixture across all groupings. The source-based argument states the conditions for applying the rule to other cases.

## Reproduce

Run `./crosscheck.py > evidence.json` from this directory with the experiment's `control` binary one directory above. The default binary check pins SHA-256 `d00054ad51a13d5b6c67d2bfcbfa8ccfbe32c27deeac6ac45dbe37caaa7c99c5`, recorded for Git `d6036f206787580a4b0f6d8548b43e1579589ecf` in the experiment setup. A different binary requires explicitly allowing it and the output then leaves the source revision unspecified.

The checker creates and removes a disposable independent repository, uses exact Delta IDs and guarded zero-checkout edits, and exports only to local branches in that fixture. It reads the fixture's Vepo SQLite parent graph in read-only mode. The JSON records exact input and output IDs, conflict records, comparison ancestors, and complete expected tree leaves. Git fixture identity is fixed, while Vepo provenance timestamps can change Delta IDs on a rerun. Expected leaf bytes, conflict shape, path modes, and selection distances are invariant across successful runs. The audit covers the pinned control on this fixture and makes no performance measurement.
