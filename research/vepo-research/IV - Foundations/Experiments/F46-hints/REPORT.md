# The advice cost of a deadline for independent trace families

Fix t≥1 waves, m systems, n≥2t−1 bits each and an integer redundant-call budget 0≤D≤m. Each system has a disjoint subcube partition with 2t−1 or 2t cells and arbitrary independent labels. A probe in one system returns one exact cell and label. Acquire all of them by the deadline with total probes at most the true sum of cell counts plus D. Before launch an encoder knowing only the count vector sends one of M messages. Feedback between waves is unrestricted. Optimize deterministic worst-case schedules. The even systems form a set X⊆[m].

Static advice predicts a superset Y of X with |Y minus X|≤D. The minimum messages for these predictions are the downward asymmetric covering number K⁺(m,D) of [Cooper, Ellis and Kahng](https://people.math.sc.edu/cooper/codes.pdf). Such predictions suffice by F45. For systems predicted odd issue a single probe then pairs. For predicted even issue pairs straight away. Two remaining cells can be probed separately by the hull rule. Only a single remaining cell may incur one duplicate, and it then completes the job. Stop at full volume. A singleton point needs only one probe.

**Even fully adaptive scheduling satisfies**

    max_{0≤w≤m} binom(m,w) / binom(w+D,w) ≤ M ≤ K⁺(m,D).

The displayed lower bound and constructive probabilistic upper bound below differ by a polynomial factor. With D/m→δ this pins down the optimal message rate in bits per system,

    (1+δ) log₂(2/(1+δ)) + δ log₂ δ,

using 0 log 0=0. In sufficiently large dimension M=K⁺ exactly. Restricted priors on the count vectors can instead allow an exponential saving even at a two-wave deadline.

## What an early probe can disclose

Fix a message. Construct a decision tree on the possible X receiving that message. In each system an adversary keeps a residual subcube and peels a chain, with opaque labels fixed in advance. Before the final wave, as long as at most two probes fall in its current residual in each wave, peel at most two mismatch cells answering them. For one probe take its half, for two in a common half take that half, otherwise peel one half and the queried half of the opposite half. Previous cells are unchanged. The exposed count never exceeds 2(t−1), so this is compatible with either total, and the replies do not depend on which. In particular exposing 2t−2 mismatch cells leaves either one whole cell or a fresh split.

The first time at least three probes hit the residual of a still hidden system in a prefinal wave, give the decision tree its count bit. Force a duplicate since some two share a coordinate there. Take their entire half as one cell and finish the opposite side with a chain of the required size. The remaining dimensions suffice by n≥2t−1 and the previous peel bound. Use those concrete cells in all subsequent replies. This is an enlargement of the scheduler's information. Queries are fixed before each batch, and branching on several such systems can be done in any order. All other probes that repeat a known cell only consume budget.

At a leaf having paid for q bits, the final batch size per unexposed system is independent of every remaining bit within this leaf. For each such system let L be the number of cells already acquired. At least 2t−1−L further queries are necessary. Predict even wherever at least 2t−L calls are allocated. The prediction contains all actual remaining evens. Every false positive costs at least one additional call independently of the q paid duplicates, so the radius there is ≤D−q.

For any fixed weight w the tree therefore describes at most binom(w+D,w) inputs. At an unbranched leaf this follows by counting w-subsets of a center of size at most w+D. A paid query with zero or one answer leaves bounds binom(w+D−1,w) and binom(w+D−2,w−1), whose sum is at most the asserted bound by Pascal. Ignore absent branches, with w=0 immediate. This proves the lower bound even when later probes respond to information revealed early.

For the upper bound at weight w with w+D≤m take uniform independent centers of size w+D. Each covers a given w-set with probability binom(w+D,w)/binom(m,w). Taking the ceiling of (1+ln binom(m,w)) divided by that probability makes expected uncovered count below one. A greedy maximum-coverage step has at least the mean gain and suffices as well. For all larger weights a single full center works. Summing gives at most a polynomial factor above the lower bound. The maximizing w is within one of (m−D)/2 by consecutive ratios (m−w)/(w+D+1). Stirling gives the stated rate.

If t=1 there are no early tests. For t>1 it suffices that no array on n−2t+4 columns with D+3 rows can have binary strength two. For example n−2t+4>2^(D+2) suffices by equal or complementary columns. Before the last wave the residual has at least this many dimensions. For up to D+3 points choose a missing two-coordinate pattern (or missing single bit) as target prefix, answering all with at most two mismatch cells. If there were at least D+3 probes, this forces ≥D+1 duplicates already on that subset. Thus on a valid protocol the counts can all remain hidden until the final allocation. This proves exact static optimality in that regime.

## When an early test pays

For t=2, n=3, Sol hints supplied a four-probe test. Probe the even-weight vertices. A proper cell hits at most two and only a whole facet can hit two. Two disjoint facets exhaust the cube, impossible with three or four cells. Thus at least three cells appear. Exact covered volume reveals whether a fourth remains when three appear. Finish it with one witness in the next wave, spending at most one extra probe overall.

For D latent bits take D groups of D+1 systems, each group homogeneous in count. This is a count promise only. All partition geometries and labels are still independent. Distinct promised vectors cannot share a static radius-D prediction since their union adds at least D+1 false positives to one of them. Static advice costs D bits. Instead test one representative per group in the first wave, querying antipodes in all others. In wave two use the now-known counts to target the remaining one or two cells exactly. Total redundancy at most D and **no advice**. On this same promise in the large-dimension regime the static lower bound again holds.

For unrestricted count vectors, at D=1 any pair of vectors can share a message by testing one coordinate where they differ. A seeded search mixing ordinary balls with arbitrary leftover pairs found no strict improvement. For m=4,…,8 it produced 6,10,18,31,63 versus the exact static 6,10,18,31,58 in [Applegate, Rains and Sloane, Table 1](https://arxiv.org/pdf/math/0205303#page=2). The last search is worse than the available static schedule. This is negative evidence only.

## Evidence

Replay python3.13 -B search.py then python3.13 -B verify.py from evidence directory. Seeds 4600+m. Manifest 0fce6cc1509a59f985288d818b622c461815225264390342e21bb70e11909066. The parity test and deferred completion worked on all 12 three-cell and 33 four-cell partitions of three bits. Checked induction on 9900 weight and radius pairs, all 2516 nonempty row sets through size four on four bits for missing pairs, and promised-vector separation through seven latent bits. Aggregate 152549 charges including reserve under 190000.

Unchanged 19ff8a32db661be40164f4590a799b19a0685e03be405ec19b2848dc346935fd, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6, Python 3.13.12. Costs unknown. No timing or native claim. Does the full cube ever benefit in exact message cardinality, or only restricted priors?

