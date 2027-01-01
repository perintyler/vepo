# Four-position rigidity and the value of a second batch

In the alternating hidden order of F265, suppose any negative reply can name an inverted pair one or three positions apart. Then two feedback batches and Θ(N) checks suffice for recovery on N=2n actions, including one passing history at every rank. A single batch still needs Θ(binom(2n,n)) by F265. For the upper bound, the alternating assumption can be weakened to odd edge lengths one or three in the hidden order. The response graph itself then determines the parity of each vertex by paths from the source.

The cause is a rigidity theorem. In a DAG with a unique source and sink and every arc of forward span one or three in each of two orders, the positions of any one vertex differ by **at most four**. The bound is attained. We use [finite-state methods for restricted permutations](https://pdfs.semanticscholar.org/4ca2/68d568b17ee638c73dd54ab32456b65bb9f8.pdf), with a difference in what is assumed. Here bounded displacement is deduced from local support, without imposing a displacement window on the enumeration. Sol parity267 explored a separate run-based approach without a proof.

## Computer-assisted proof with a small induction certificate

Fix the first order as the reference. Read the second as a sequence of its vertices' one-based reference positions. They are distinct positive integers, starting at one. Each new position after the first must be one or three above a position one or three steps earlier, by an incoming edge. When a new position is appended the entry three steps earlier must have found an outgoing edge, either to its immediate follower or to the new position. In both cases the reference difference is one or three.

There is another necessary condition. The **smallest missing** positive integer has a predecessor in the placed set since all smaller reference labels are placed. This predecessor must be among the latest three entries, with reference difference one or three. After a full word the virtual next value N+1 also satisfies this, because the last vertex is the common sink at reference N.

Normalize positions relative to the next unread index. Record the smallest missing offset s, the finite set D of occupied offsets above s, and the last up to three offsets in chronological order. Offsets below s are unavailable, incorporating the left boundary. Start at (0,∅,empty). The exact transition used for this necessary-condition test is:

1. For an empty tail try x=0. Otherwise try adding one or three to the last or third-last tail value when present. Discard x below s or in D.
2. For a full tail (a,b,c) require b−a or x−a in {1,3}. Append x and retain the latest three values.
3. In D union {x} find the first unused l starting at s. Require l−1 or l−3 in the retained tail. Replace s by l, drop occupied values below it and subtract one from all stored numbers, including l.

The explicit 48 triples in states.json contain the start. They close under all 70 accepted transitions, every accepted x is even and |x|≤4. The test is a finite induction for arbitrary N. In induction.py an absolute prefix generator first produces the triples and a second direct implementation of the relative rule verifies closure and the bound without any cutoff on x. walk.py found the same invariant with a guard that never triggered. The sequence (1,4,7,2,5,8,3,6,9,10) has displacement four. Connect every pair with both differences in {1,3} in increasing directions. Each vertex except the common first and last has both supports, as checked directly.

## Constructive second batch

Batch one asks singletons and complements as in F266. Construct trial prefixes in topological order with correct parity, enforcing that an entry three positions back has no remaining successor after the next addition. The same proof bounds displacement of every trial prefix against the unknown order. All incoming edges are respected. The first three conditions above apply, including the smallest-missing test, because an earlier placed predecessor with a pending successor cannot be older than the last three. A completed trial ends at the common sink.

A partial history needs only its last three labels to determine further moves. Except for the source, candidates must be successors of one of these three and cannot be in the triple. Any earlier occurrence would contradict topological order. All parents of the candidate must be in the triple. Check the outgoing deadline of the oldest, and the parity condition. Every placed vertex reaches the triple, since older vertices have successors already placed, so the ancestor closure determines the entire prefix set. Merge identical states at each length. With at most five reference choices for each position, there are at most 125 states per length. No reference order is needed to construct them. The promised graph has at most two children per vertex. This gives linear many state transitions and one representative history per state via backpointers, with constant-size labels. Materializing full orders can require quadratic output size.

Query one schedule per possible prefix set, including only states that can complete if desired. Every true prefix occurs. Passing sets identify the word and give all positive ranks to the F264 auditor. Alternatively recover one reference layout first and query only masks on its eight positions surrounding each cut, since earlier and later membership is forced by displacement. The information lower bound of F265 gives linear necessity.

## Limit at span five

Two disjoint chains with common source and sink admit quadratic many alternating prefix sets at odd span ≤5. In every round take two consecutive vertices of the first chain, then two of the second. Optionally lengthen one run to four. Each chain step has distance one, three or five and each label retains its parity. Over L rounds choose a,b extra runs for the two chains with a+b≤L. In the next 2L rounds equalize by giving each chain L extras in total. With 16L+2 vertices there are binom(L+2,2) distinct midpoint prefixes. This rules out the rigidity proof there. Query lower bounds require a separate argument.

## Record

Run python3.13 -B walk.py, induction.py, prefixes.py in that order in a disposable copy of this directory. The second emits states.json. The third compares the local transition to explicit placed histories for all singleton and complement choices through N=6, then 120 and 48 seeded instances at N=8 and 10 (seed 267). It checks the lower construction through L=32, giving 561 prefixes for 514 vertices. Structural charges 166+982+2051+783=3982. Inference unknown. Saved 619b4c9b016a58ef3178e3ad4b772585b9538b9fd22da899f97c273e2e8a903a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest c688f91986be27e4f414aa2f3506b7fea0aae395f2e8677a6c4ec1e1e9838a26.

Next test an implementation that converts short failure explanations into this two-batch certificate. Challenge it with malformed, contradictory and overlong explanations.
