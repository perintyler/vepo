# Two batches on every host

TwoWave.compile(scripts) compiles BULK histories. TwoWave(support, outputs) also works directly. Inspect front and call validate(index, point) for the decision and actual batch sizes. Execute uses the first point. Minimize worst work then empty work or select any Pareto point. SUBSIDY bounds rounds only on the designated input. Here **every** host gets at most two parallel query batches. See [ordered search in rounds](https://arxiv.org/abs/2012.00738) for the chain setting. Branching yields an exact polynomial optimization.

## Normal form

Choose any subset C of internal trie nodes for subtree counts in batch one. Nesting is allowed. Call a node covered if it lies in a zero-count subtree including its root, or is a strict ancestor of a positive cut. Every uncovered node needs its ordinary test, an exact leaf at an internal node or a count at a target. Those tests in batch two suffice. The worst cost is exactly

    |C| + maximum number of uncovered nodes.

Maximize over every assignment of occupancy to cuts with no positive below a zero. Every assignment is possible. For the empty cost use all zero. Even exact integer-count policies with arbitrary additional probes in batch one cannot beat these two costs simultaneously or individually for their chosen internal count set C.

To prove it, answer each positive cut by the number of positive cuts in its subtree. Place one spare file in a fresh child branch of every positive cut. Answer all other probes in batch one as empty. This fixes batch two. Choose all fresh labels to avoid every off-trie query in both batches. This is possible because only the totals were specified. Sol twowave289 independently gave the all-positive construction.

For each uncovered p there is no positive cut strictly below it. Take the spare belonging to the closest enclosing positive cut including p if present, or use one extra file otherwise. Compare two placements of this file.

* For internal p use a fresh child of p versus a file at p. All counts agree. Only an exact test there distinguishes.
* For target p use a fresh sibling of p versus a fresh descendant. Only count(p) distinguishes. A top-level target can use a fresh top-level sibling.

The vacant and conflicting hosts preserve every first answer unless that ordinary test was already made. Thus each extra first probe pays for at most one uncovered node. This is a lower bound on the entire second batch because its queries must be chosen together. The all-zero transcript itself is also the empty transcript, giving the second lower bound. Thresholding counts to Boolean occupancy is therefore lossless at two batches despite THICKET's fully adaptive separation.

## Dynamic program

For each subforest keep triples (k,e,a) for cut count, total cost on all zero, and largest total with at least one positive cut, with a = negative infinity if impossible. An isolated terminal has (0,1,−∞). Disjoint forests add k and e. For active cost take the maximum of left active plus right worst and left empty plus right active.

Attach an internal root above a forest. If uncut it adds one on empty and nothing on active. If cut the result is

    (k+1, k+1, 1 + max(e+1,a)).

On zero the whole subtree clears. On positive without a deeper positive, the root itself needs a leaf check and all lower cuts are zero. A deeper positive already clears the root. These monotone operations permit discarding every dominated triple. At most O(N²) survive per table by keeping only the least a per (k,e) on N nodes. Pair products and explicit dominance checks are polynomial, including recovery of the cut sets. At the root take nondominated (max(e,a),e).

An antichain argument alone underprices long chains. A deep cut eliminates many ancestors on positive but leaves them all on zero. The recurrence accounts for both events and recovers LOCATE on chains.

## Evidence

Run python3.13 -B -m unittest test_twowave. Literal arbitrary first batches and last-batch hitting sets on small finite hosts through five nodes matched both costs in 4,036 subproblems. Direct cut and occupancy enumeration through eight nodes agreed across 29,290 pattern candidates and 100,746 host executions. Single paths through length 23 matched the closed budget algorithm.

The pinned Git support d6036f206787580a4b0f6d8548b43e1579589ecf has 19 nondominated points. At minimum worst work, 20 first queries lead to 376 second on empty and 481 on a dense success. All 946 singleton conflicts rejected before mutation. The dense witness reached the exact worst bound at every point. Selected results follow.

| Worst probes | Empty probes | First batch |
|---:|---:|---:|
| 501 | 396 | 20 |
| 502 | 226 | 16 |
| 503 | 146 | 16 |
| 504 | 94 | 15 |
| 505 | 55 | 16 |
| 514 | 23 | 13 |
| 523 | 18 | 9 |

The cheap end on empty requires many more worst probes than SUBSIDY because its adaptive fallback must now fit a single remaining batch. Next bound the rounds needed for simultaneous optimal work on all hosts.

Sun Dec 20 04:50:27 UTC 2026 parent ce9860b184a2707bf6e2c706cb55f433e397732c6bec4fe97a3219e655b77981 new 9e6813bb9ba412afba6d2e8048d0c921a496862620e3503740f77c7a44512264 op 3590. Clean CLI MCP 2bb27f6. Verified 790 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 795 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol twowave289 supplied the positive-count lower bound. Next characterize three and four waves.

Evidence manifest SHA-256 25b74ac09c7ce92b8f990ac8d26c7f768d643f7f4162e5cf56bbe1a944913701.
