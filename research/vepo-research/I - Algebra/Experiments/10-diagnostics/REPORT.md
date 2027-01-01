# A third receipt contract between a binary test and a full diagnosis

Round 3 verified peer transfer. Commit guards are evaluated against one fixed snapshot, independently and without installing any changes. All ordered subsets are legal. At most d of n≥d≥1 guards fail. A call returns the name of the first failed guard in its order, or pass. This differs from both the Foundations F09 binary receipt and its complete labels. The Possibility union criterion transfers to the all-pass bit for each subset, since an ordered test passes iff every included singleton passes. Ordered failure labels are stronger. Neither argument permits suppressing the fallible acquisition in Computation's model.

## Exact minimum

Adaptively spend at most d calls. Test in one order and after failure resume strictly after that name. Stop at pass, the end, or the d-th failure. For every size-d fault set S, distinguishing S from S minus x requires that some query along the S branch report x. Otherwise induction gives identical transcripts. This proves the lower bound. For a fixed batch the same witness condition is necessary for every S and x in S. Extend each ordered subset to a permutation by appending omitted names. No witness is lost, though extra witnesses can appear. Conversely if each member of each d-set occurs first among that set somewhere, the same holds for every smaller set by padding. Collect exactly the reported names.

Thus the fixed minimum is the classical suitable permutation number, see [Chan and Jedwab](https://arxiv.org/abs/1603.02807). The transfer treats first atomic errors under independent tree guards. It makes no priority claim about suitable permutations or group testing. Opposite orders solve d=2. One order cannot distinguish its first two names both failing from just the first failing. A Sol reviewer independently proved both bounds and supplied the smallest adaptive gap. At n=5,d=3 three orders would need distinct heads, else a triple repeats a winner. The remaining two names must see opposite orders in every pair of permutations by taking a triple with each head. This is impossible. Four suffice with distinct heads and fifth name second in every order. For n≤4 use one order for d=1, reversal for d=2, all heads for d=n, and three heads with the fourth second for n=4,d=3.

## Minimal observer witnesses

If two readable typed trees are equal no fixed deterministic tree-only continuation distinguishes them. Availability also requires provider state. With typed values F and G differing only in executable mode, take the empty tree versus p:F. The same transaction puts F at p guarded by absence then puts F guarded by exact G. Both reject. The first fault is at step 2 versus step 1. These are minimal for distinct step numbers given a single path and a pair of distinct trees. For equivalent plans on the same input, compare moving p to q guarded by exact F against a present move then putting F at q guarded by exact F. They have the same nonempty domain and result. The input p:G with vacant q gives different failing step and path. Therefore substituting a compiled plan on success can be safe while diagnosis still needs the original script.

## Evidence

Python 3.13.12. From the Slot at vfr-1219-algebra 1e0ed7a467738006cabefba57924fd6d7af1ecf3035dd394eb639f356772b89f, clean 2bb27f6, Git d6036f206787580a4b0f6d8548b43e1579589ecf, run python3.13 -B with this experiment's receipt.py path. Compare stdout to result.txt. 51,930 permutation families through n=4 with 1..n orders matched the criterion. Both typed witnesses replayed. On all 249 first-parent transitions, each mutation replaced a present leaf by the same OID with different mode, or filled a vacant path with a synthetic leaf. These are typed in-memory fixtures, no native source withdrawal. No path-comparability exclusions. Isolated checks established 249 clean trials, 1756 single faults and 1507 adjacent double faults. Every double was masked as its first singleton in a forward scan. Both plans recovered all fault sets.

| Observer | Calls | Atomic guard visits |
|---|---:|---:|
| Isolates | 79004 | 79004 |
| Fixed forward and reverse | 7024 | 82516 |
| Adaptive suffix | 6526 | 61638 |

A call here is an instrumented Python request to the guard interpreter. The fixed pair increased visits despite substantially fewer calls. The adaptive plan saved 17366 visits under the stated promise. Each visit can scan an entire manifest. No CLI, physical acquisition, runtime or author savings follow. If faults are not sparse, a missed third fault is possible. A target-level unavailable receipt without an atomic failing path, an omitted readable parse receipt, and an actual bad guard are different observations. A fresh grouped provider call might fail independently and defeats the premise. The next question is which probes still recover every required label across such availability boundaries. No Slot changes. Reviewer inference costs unknown.

Evidence manifest SHA-256 504d3b56ca8eae943355cf0016062178a29849f42d085e925a0742d335dc0db1.
