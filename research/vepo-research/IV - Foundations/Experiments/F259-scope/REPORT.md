# What does knowing the scope of checks buy?

Use the realizable endpoint problem of F258. True prohibited prefix patterns have total arity ≤3 and mention at most two free actions, with m≥2 such actions and h≥1 ordered checkpoints. Given two legal orders connected by safe adjacent swaps, count the smallest number of **additional passing schedules** proving this connection under every compatible model in the candidate class. These are certificate sizes with full knowledge of the true rules. Search for the witnesses can cost more.

* With the same arity promise for candidate models, the worst cost is Θ(m min(m,h)).
* If candidates may use arbitrarily many checkpoint guards, still with at most two free actions, it is O(min(mh,m³)), with a matching cubic lower bound when h≥C m³. The actual system in the lower bound is still ternary. Thus syntactically wider hidden checks can impose a real evidence penalty even when they do not occur.

## Known arity

Use the F249 monotone path. For a given pair of free actions and one of its four binary patterns, retain a path schedule attaining the earliest gap with that pattern at any prefix, and one attaining the latest. If no occurrence exists no witness is necessary. Any two-free-action rule with at most one checkpoint guard would exclude a prefix of gaps, a suffix or the entire range. If violated anywhere along the path it is already violated at a retained extremum. With only one free action, presence can occur in a given gap if the execution gap is that early or earlier, absence if that late or later. Along a checkpoint-monotone path both extremes are covered by the endpoints. Pure checkpoint predicates have the same behavior everywhere. Thus all path schedules pass in every compatible candidate. This costs ≤8 binom(m,2), also bounded separately by F258's mh.

For the lower bound concatenate independent copies of the F258 grid in series. Choose n=floor(min((h+1)/2,m/4)) for m≥4, using 2n−1 checkpoints. Each grid needs 4n−1 actions. A further left-moving carrier connects the final right-moving exit of one grid to the first right-moving entry of the next, descending from the relevant last level to the relevant first level. Both rules are the ternary flip precedences used in F258. This is still one chain after inserting skipped vertical movements. At n=1 the two levels coincide and a single carrier event suffices. With floor(m/(4n)) copies the chain forces Ω(mn) distinct additional witnesses. Ignore extra checkpoints and actions, inserting the former at the end and the latter in fixed positions in the exhibited schedules. Any expanded positive history projects back to a valid history of the construction. The one-checkpoint alternating example handles the remaining bounded sizes.

## Compression against arbitrary checkpoint guards

Within each gap only the effective forbidden membership patterns on the free actions matter. A true two-action pattern can be forbidden on a prefix and a suffix of gaps. A rule forbidding presence of a single action on some gaps is equivalent to placing it after the last such gap. Dually impose the earliest bound for forbidden absence. Hence O(m²) boundaries suffice to describe the true sequence of local requirements, independent of h. Sol scope259 suggested stretching homogeneous regions, after clarifying that prefix predicates refer to sets.

Keep every checkpoint at which the effective set of rules changes separate. Bundle consecutive remaining checkpoints, breaking wherever a free action of either endpoint lies between them. There are O(m²) groups. Retain one representative per group. Project the actual checkpoint-monotone path by deleting other checkpoints. To lift a projected schedule, put all checkpoints of each group consecutively where its representative appeared. This is safe in the true system. Every moved action stays within its original homogeneous stretch of gaps, and the inserted checkpoints repeat an already tested state there. The endpoints are unchanged. Each projected schedule now has a vector of memberships at the representative cuts. Retain one lifted passing history for each new vector, using the given endpoints. There are at most O(m³) changes, as each of m actions crosses each representative at most once.

In any compatible candidate even with wider guards, successive retained vectors change bits of only **one action**, possibly at several checkpoints. By F247 every varying nontrivial implication class needs two distinct actions. Thus no such class can change, so the endpoints remain connected. The direct F258 bound still applies.

## Cubic lower bound from one-sided precedence rules

Use n≥2, window length L, and n² ordered windows of L internal gaps each, separated by two unused gaps. Index them by (i,j) in row-major order from zero. The main actions are a permanent chain x₁<…<x_n and one extra z. In even windows require x_n before z, in odd windows z before x₁. Here a precedence means a forbidden mixed membership state throughout the gap. A direct restriction to one window might need two checkpoint guards. We implement the same implication with only one-sided rules.

For each parity separately, build a directed graph with terminals s,t denoting the required precedence s before t. Directed edges are active on prefixes or suffixes of gaps only, so each uses a single checkpoint guard. A path active in the same gap implies its endpoint precedence by transitivity of membership. This is reachability in individual [graph snapshots](https://www.cse.iitd.ac.in/~srikanta/publication/icde-19/icde-19.pdf), with no traversals across different times in this argument.

* For each row i connect s to a_i and c_i to t, each via a private intermediate action, activating one edge from the row start and the other until the row end. The path is available just during that row.
* Use one shared action b_j per column. For each window (i,j) of the indicated parity make a_i→b_j active until its end, and b_j→c_i from its start.

A complete s-to-t path needs both terminal connections, selecting the same unique active row. Its middle edges therefore select a single window exactly. This remains true at each cut using the **union** of the two adjacent gap graphs, with activation extended to cuts incident to the window. Indeed the rows and windows remain separated even with that extension. No union contains paths of both parities. The private networks are internally acyclic, and a cycle through the main chain would require both parities. Consequently every gap graph and neighboring union is acyclic.

Start with all actions in the first gap, end with all in the last. Move the entire list across each successive checkpoint in a topological order of its two adjacent graphs, exchanging the checkpoint with the actions one at a time. Before each crossing sequence reorder within the current gap, possible by the linear extension property. This proves connectivity in the true system.

For every selected gap and every consecutive core pair a certificate must expose the split pattern where the earlier member is present and the later absent. Without it a candidate can forbid the missing pattern in just that gap. Together with chain precedence it forces equality there and blocks the path. Neither endpoint exposes it in an internal gap. This gives n²L(n−1) demands.

A history whose core chain is partially executed somewhere in two windows remains partial in every intervening window. Partial progress requires z absent in even windows and present in odd ones. Membership of z only increases, so at most two windows can have any such observation. Within a window of length L there are at most L+n−1 split observations counted as distinct demands. At one gap a partial prefix exposes exactly one consecutive split. Each change to a different partial size requires another chain action, and the partial sizes run only from 1 through n−1. The lower bound is therefore

    n² L(n−1) / (2(L+n−1)).

Here m=11n+1 including the two networks, and h=(L+2)n²+1. Taking L=n gives Ω(m³) and unused actions or checkpoints can be added as above. Varying L also gives Ω(h) between quadratic and cubic scales up to constant factors. Which upper bound is sharp between those scales remains unresolved.

## Computational record

Python 3.13 -B matrix.py with stdout and stderr redirected, seedless. The script checked all twelve listed gap and union constructions n=2,3,4,6,8,10 and L=1,n, including the required reachabilities, DAGs and order of each crossing list. At n=10,L=10 there were 111 free actions, 1201 checkpoints and 9000 demands with per-history upper bound 38. Independent enumeration of the projected chain and z gave at most 4 and 3 observations for (n,L)=(2,2),(3,1). The program reached its registered 650000 limit in the final projected control (3,2). Expect a nonzero exit at the guard and a path-dependent traceback. No result claimed for the incomplete control. Earlier completed checks stand. No retry here. Inference unknown. Saved 872f951abc3f1d0ab7742670e76f8fe4dd143e23585f670355db71291bad4e38, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 1d8ecfcd75e03e9d09e765f6813c0a7aa331644b4f77f01d8daeb2e9d8a44c34.

Next seek the full interpolation law by charging necessary evidence simultaneously to intervals of gaps and to distinct dependencies, and validate the incomplete control using aggregated gap states.

