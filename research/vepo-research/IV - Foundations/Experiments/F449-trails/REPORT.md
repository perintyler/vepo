# Exact counters convert parity ambiguity to a factor problem

Saved 00b75af7cd6dc83498b1a1bf58e5bf67cbe6390648ebd51aedd1d76d65b03c09, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 0852e485764d64db0756d4dc5ab23ef6899365698cd1a7e8e402030036f5b. Finite simple group graph. Each incidence of an edge with a vertex stores one arbitrary site bit. Read the exact sum at each vertex and parity across both endpoints of each edge. Private site bits, if present, are observed and subtracted. No read quota. Exact recovery for a particular state is possible iff it has no nonempty closed trail of distinct edges in which the two incidences used on each visit to a vertex have opposite bits. Edge bits at opposite ends need not agree.

## Proof

To keep edge parity every edge has either both bits toggled or neither. A subset H can be toggled iff each vertex sees equal numbers of zero and one incidences in H. In particular all degrees in H are even. Pair each zero to a one locally. Following edges and then these local pairings decomposes H into alternating closed trails. Conversely any such trail is a valid toggle, including one visiting some vertex more than once. At degree at most three a nonempty balanced subset contains a simple alternating cycle. The even degree at every visited vertex must then be two.

Sol trails449's smallest degree-four example has two triangles sharing just a vertex. Both ends of each edge agree. Starting from that vertex the two cycles have edge values 010 and 101 respectively. A single cycle changes the shared sum by two. Together they preserve it. A bipartite variant uses two squares sharing a vertex, with each of the six outer vertices assigned opposite incident bits and the shared vertex given two zeros on one square and two ones on the other. The two squares work together even though neither works alone.

## Constructive decoder

For every even address keep the original edge, selected iff both bits equal one. For each odd address subdivide its edge by a new vertex of required degree one. Its selected side tells which endpoint bit equals one. Require original vertices to have their observed degrees. This is a bijection with graph factors of prescribed degrees. For feasibility one may use the [Tutte reduction to perfect matching](https://pdf.sibeliusp.com/1195/co342.pdf#page=72). Make a port per incidence and join opposite ports. At each vertex add degree minus demand local dummies each connected to every local port. A perfect matching uses exactly demand many external ports. Reject invalid demands. Dummy permutations do not represent additional states. To test uniqueness, find one factor then for each original decision force its opposite and test again, adjusting the demands of endpoints when forcing an edge. This takes polynomially many matching calls. The finite checker enumerates factors directly.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. On a square only 16 of 256 states are ambiguous, giving eight classes of two. K4 has 208 classes of size three, breaking the single-wave power-of-two rule. On two joined triangles 32 states had ambiguity without a simple alternating cycle. Exhaustive incidence, balanced subset and factor counts agree. 502400 units including replay. Inference unknown. Next price typical ambiguity on random architectures.
