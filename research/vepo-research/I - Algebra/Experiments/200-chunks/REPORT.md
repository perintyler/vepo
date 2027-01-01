# Exact parallel validation by disjoint composition

Take one proposed completion bit per job. Recognize whether the selected jobs form an ideal. A worker owns any subset S. Its output must support every assignment on the exterior. Internal rejection is terminal. This observer permits forgetting job identities that exact progress recovery must retain.

## The minimal message

If the selected subset x fails to be an ideal on S, reject. Otherwise return two exterior masks

    L = downward closure of x outside S
    Z = upward closure of S minus x, restricted to the exterior.

The valid exterior assignments are exactly the ideals of the exterior containing L and avoiding Z. Both endpoints L and the complement of Z in the exterior are attainable, by downward and upward closure respectively. Thus equality of messages is exactly indistinguishability under exterior assignments. Different live messages have a distinguishing assignment, and each has some accepting completion. This applies the context principle of [tree automaton minimization](https://www.eecs.harvard.edu/shieber/Projects/Transducers/Papers/comon-tata.pdf#page=29) to a typed family of disjoint job subsets.

To compose disjoint messages take any representatives. Reject if either child's requirements within the other are unmet. Otherwise union each pair of masks and restrict to the new exterior. Replacing one representative leaves global validity unchanged for every assignment on the other child and exterior together. Replacing the other does too. Hence the operation is well defined, associative and symmetric on disjoint domains, with a terminal rejection outcome. Each deterministic worker in a tree needs at least these live states. The rejection signal can be separate.

chunks.Recognizer compiles from leaves up, keeping one representative per live state just during compilation. At runtime one table index per internal node suffices. Single isolated jobs have one possible message. The implementation uses Python tuples of integers and -1 for rejection. The tree defines parallel dependencies and the supplied interpreter executes sequentially.

## A quadratic width bound

For a contiguous chunk between two topological cuts with live widths u and v as in RESIDUALS, L lies in the earlier prefix and has at most u possible values by CUTRANK. Z lies in the later suffix and has at most v values, since one can select the whole preceding prefix and the chunk selection to obtain it. Thus a balanced tree over a width-w schedule needs at most w² live messages per node, with at most w⁴ entries per combination table. The height is the ceiling of log₂ n. This is a bound for the fixed verification predicate.

## Evidence

Run python3.13 -B -m unittest test_chunks. For 1,099 forward-edge DAGs through five jobs, compared the entire equivalence relation with literal completion sets on 254,253 subset assignments. Checked all contiguous bounds and 67,732 full decisions across two tree orders.

For d6036f206787580a4b0f6d8548b43e1579589ecf each of the following 249-leaf trees agreed with direct prerequisites on 1,000 seeded valid ideals, one bit flip per ideal and 1,000 random assignments. Of these 3,000 inputs, 1,066 were valid.

| job order | tree | depth | peak live labels | table entries | rejecting entries |
| --- | --- | ---: | ---: | ---: | ---: |
| chronological | serial | 248 | 19 | 3,787 | 819 |
| chronological | balanced | 8 | 26 | 4,703 | 2,311 |
| 199 optimal scan | serial | 248 | 10 | 2,669 | 448 |
| 199 optimal scan | balanced | 8 | 13 | 3,217 | 1,462 |

The reorder saves 1,486 balanced entries. Compared with the optimized serial chain, balancing costs 548 entries and removes 240 dependent stages. Successful validation still takes 248 internal lookups. The optimized balanced tree could store each entry in four bits including rejection. This counts logical work and depth, with no latency claim.

## Boundary of the law

For prerequisites a,b of c, the worker on a,b cannot distinguish selecting just a from selecting just b. Both block c. Union each selection with just a. Only the second now allows c. This is minimal since a proper chunk needs two vertices and a nonempty exterior. Disjoint composition is safe while same-domain union needs a finer congruence. That stronger observer is next.

Sat Dec 19 23:30:19 UTC 2026 parent f29c109a78ce52cd424b2a59f85f05cc7aa5acc828d22bc2ad80eea5ed6381c0 new 1432bddbaafa66e931042d9a832980e2aba355d65dcfc58d69a1bb86e8309896 op 3451. Clean CLI MCP 2bb27f6. Verified 523 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 541 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol chunks_review validated minimality, width bound and three-job union failure. Next add same-block joins.

Evidence manifest SHA-256 6eba9a13de971bdaaf211aa66b0a9b55ba133429ad6ea9e7fd56e26e52437117.
