# Group setup after individual prediction stops improving

Uniform opening X of m names out of n=2m≡4 mod 6. First disclose whether a fixed anchor is included (b=1) or absent (b=0). After receiving any further message, choose a partition of the N=n−1 other names into g=N/3 triples. Charge one unit per triple touched by the opening. Every posterior given all messages must retain probability ≤p=m/N of exactly one hit on every set of at least two names. This allows adaptive fault selection. Individual and pair setup payoffs cannot improve after the anchor disclosure by F101.

**Theorem.** For n≥10 the exact conditional minimum cost is

    n/4 + 1{b=0 and n≡10 mod 12}/4.

At n=4 inclusion of the anchor leaves one hit among the other three with certainty, so the required protocol is infeasible. In the large-panel limit a fixed triple partition costs 7/8 per triple, whereas the best safe disclosure costs 3/4. More generally, the least limiting number of additional fixed-length message bits per triple to achieve limiting cost ≤3/4+x is

    R(x) = 1 − h₂(4x),      0≤x≤1/8,

where h₂ is binary entropy. The same limit holds for mutual information per triple conditional on the anchor. The rate is for vanishing per-triple excess, not exact attainment of the finite minimum at the endpoint.

## Exact cost

Write N_j for the number of triples with j hits, r=m−b. Each pair has separation exactly p since this holds on average over pairs for every balanced opening. Counting the two split pairs per mixed triple gives E(N₁+N₂)=Np/2=n/4. Since r=N₁+2N₂+3N₃,

    E(N₁−3N₃)=b,       expected cost=n/4+E N₃.

At b=0 and odd m the pointwise parity constraint N₁+N₃≥1 implies E N₃≥1/4.

Choose a uniform partition and one of these profiles, filling remaining hits with doubles and remaining triples with zero. Randomize uniformly among assignments consistent with the profile.

| b | r | (N₁,N₃) |
|---|---|---|
| 0 | even | (0,0) |
| 0 | odd | (1,0) with probability 3/4, otherwise (0,1) |
| 1 | odd | (1,0) |
| 1 | even | (0,0) and (2,0) equally |

This generates a uniform opening given b by permutation symmetry. Reverse the channel by Bayes' rule and report only the partition, keeping the profile private. Within-triple pair separations are correct by the counts, cross-triple separations by symmetry and the fixed total. The anchor pair separations follow from uniform marginals on nonanchors.

For any set of at least four nonanchors, a single hit forces one of two specified disjoint pairs to be empty. Each pair is empty with probability ≤p/2. An included anchor and at least one other name give single-hit probability ≤p by checking absence of that other name. An excluded anchor is simply deleted, with the remaining singleton case having probability p.

For three nonanchors let u,v,w be their all-hit probabilities when they occupy one, two or three groups. Set a=r/N−p/2, the all-hit probability on a pair. Counting a third hit given a specified pair yields

    u=E N₃/g,    v=[a(r−2)−u]/(N−3),    w=[a(r−2)−4v]/(N−6).

The one-hit probability is 3r/N−6a plus three times the respective probability. For b=0, u≤3/(4N)≤p/3, v=p/4−u/(N−3), and w≤p/4 since 4u/(N−3)≤p/4 for N≥9. For b=1, u=0, v=(N−5)/(8N), w=v(N−7)/(N−6). The one-hit probability is then at most 3/N+3v≤p for N≥9. Sol triple_groups independently obtained the exact profiles, parity obstruction and mixed-group proof.

## How much communication buys this saving?

On each posterior encode a triple's three membership bits by their parity and two of them. Given the message and b, subadditivity and concavity bound total conditional entropy by 2g+g h₂(E(N₁+N₃)/g), with the expectation taken over the posterior and then averaged over messages. The parity fraction equals 4 E N₃/g+b/g. Prior entropy given b is log₂ C(N,r)=3g−O(log g). Thus the information needed per triple is at least R(x)−o(1), for either anchor value or averaged by concavity. A fixed-length message cannot cost less than its information.

For each x take the optimal profile mixture and make floor(xg) exchanges, each replacing three doubles and one empty triple with three singles and one full triple. This is feasible for sufficiently large g and preserves r and N₁+N₂. The limiting group fractions are

    (1/4−x, 3x, 3/4−3x, x).

All pair conditions persist. In the preceding triple formulas u→x, v,w→1/8. Thus the one-hit probabilities have uniform slack for nonanchor triples. Each profile's uniform assignment count equals

    g! · 3^(N₁+N₂) / ∏ N_j! = 2^[g(2+h₂(4x))+O(log g)].

Indeed the eight possible patterns are asymptotically uniform within each parity class. This attains the information bound and also gives a uniform upper bound B=2^[gR(x)+O(log g)] on each conditional-to-prior likelihood ratio.

## From information to fixed length

Fix b. Draw M=ceil(B g^8) uniform partitions independently in advance. At any particular opening, their posterior-to-prior ratios lie between zero and B and have mean one. The probability the empirical mean deviates by more than g^−2 is at most 2 exp(−M g^−4/(3B)) by multiplicative concentration after dividing by B. Union over ≤2^(3g) possible openings gives a deterministic list with simultaneous relative error ≤g^−2.

Use these M posteriors with equal weights totaling 1−1/g. The residual needed to give the exact prior, normalized to mass one, is pointwise within relative O(1/g) of the prior and nonnegative. It is one additional message. Its pair separations and individual marginals agree exactly by subtraction. Its nonanchor triples have slack under the uniform prior, so the small relative perturbation is safe. The pair argument above covers larger sets and the anchor. Assign an arbitrary partition to this extra message. Its contribution to normalized cost vanishes. Reverse this exact mixture to produce the channel. Fixed-length coding the index costs gR(x)+O(log g) bits. The argument is existential and may require exponential computation or storage.

Compare [Petrank and Rawitz](https://csaws.cs.technion.ac.il/~erez/Papers/PetRaw-POPL.pdf) on grouping data for cache behavior and [Cuff and Song](https://arxiv.org/pdf/1307.8327) on source coding with a random codebook. Here the verification constraint freezes all pair moments and fixes the parity budget. A residual posterior preserves the exact prior and every per-signal guarantee. This is a model of shared setup, not a measurement of Vepo cache performance.

## Evidence and controls

Python 3.13.12, python3.13 -B verify.py. Direct labelled cases at n=10 and rational profile checks through n=598, including x=1/32,1/16,3/32,1/8 from n=100. At 598 with anchor absent the last four empirical information costs per triple computed from exact counts are .47547,.21923,.07786,.02704 bits. Charged 93285 under 180000. No inference or timing comparison. Manifest 6f7f7984eed225267d24f924bfbadb5d35a908d4e54eb8a61bf90ca8da390f77.

An evidence note was inadvertently checkpointed as info.md in the Slot at 281b922786e21f73bda27fb9e737f91ff3392330fabd355bb96de4e44c9b16a2. Its prior absence was checked at b364fe6a7e67d5bce4a3d3a4e7584c61e454582a901feea7952ce95005b8b509. The new file alone was relocated after full ID and byte verification. Its copy is retained in evidence. The current Delta source diff matches the prior one exactly after its revision header. The intermediate revision remains local. Scoped Vepo check ran formatting only with the host lockfile warning, and all 108 direct Python tests passed again. See incident.md. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 67e1ed143863523e7f50a711648ba4cec0343f3015b60478de19343a8c35072f, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Can larger groups store more usable information per required setup, or do the same second moments force a universal law?

