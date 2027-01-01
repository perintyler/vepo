# Round 4 transfer. How much can a certified diagnostic class replace?

A request lists any subset of paths. At most one path U is persistently unavailable, or none. On U the request returns a single anonymous erasure and no other labels. Otherwise it returns all requested named diagnostics. Metadata and the assignment of paths to classes are certified independently. Each class has one unknown stable binary diagnostic, independent of all others in the sense that every assignment is allowed. The goal is to infer U and every readable diagnostic. It permits inference of a class member's value without a fresh receipt for that member. This narrow contract is key.

**Fixed batch criterion.** Use b probes and name each path by its incidence word. The words must be distinct and nonzero to identify U versus any alternative, fixing all diagnostics to zero. For each possible loss u (zero denotes absence) and each class with a remaining member, the class union must have a bit outside u. This is necessary by changing just that class's diagnostic and sufficient by reading it on a successful probe. Requiring actual acquisition of every readable member instead amounts to singleton classes and restores the antichain limit of F11 and Possibility under this suppression boundary. A returned missing path name would be extra information and is excluded here.

For n≥2 the full word is also impossible since its loss permits no successful probe. In fact n≤2^b−2 even adaptively. With 2^b−1 paths and absence, the all-zero payloads require a full-depth binary decision tree with every leaf used. Its all-erasure leaf allows flipping a readable payload.

## Exact saturation theorem

Let b≥3, H=2^(b−1)−1, and prescribe a partition of 2H paths into s singleton classes and m larger classes of arbitrary sizes. A fixed design exists exactly when

    s ≤ b     and     m ≤ H−s+floor(s/b).

Every nonempty proper code must occur. A singleton needs a maximal proper code (weight b−1), or its value disappears under a different loss. Every larger class needs union equal to the full word, or loss of its own union code hides a required label. There are bH one-bits among all words. Hence s(b−1)+bm≤bH, proving necessity.

For sufficiency assign distinct maximal proper codes to the singletons. These break s of H complementary pairs. If m≤H−s, give each remaining class an intact pair and distribute unused words to fill sizes arbitrarily. In particular **every partition without singletons saturates**, even with many odd classes.

The remaining case has s=b and m=H−b+1. The sizes d_i≥3 have sum of excesses over two equal to b−2. Make them internal degrees of an unrooted tree with b labeled leaves. Put the internal vertices on a path and attach leaves to fill degrees. For each internal vertex take as its words the sets of leaf labels in each incident direction. They partition the full word. Leaf edges consume each unit once. Internal edges supply both orientations of a complementary pair with at least two leaves on each side. Distinct edges induce distinct splits since intervening internal vertices have an additional branch with leaves. With p internal vertices exactly p−1 intact pairs are consumed, leaving H−b−p+1=m−p pairs as required. This uses the standard [leaf splits of an unrooted tree](https://cs.au.dk/~gerth/papers/wabi03.pdf) in an observation design. Compare [complete separation](https://www.sciencedirect.com/science/article/pii/S0021980070800382).

## Negative controls for the native comparison

At b=3 take class pairs (1,6), (2,5), (3,4) in binary mask notation. Losing 6 leaves direct labels only at 1,3,5. The diagnostics at 2 and 4 are inferable and neither has a direct successful receipt. Two losses at 2 and 4 produce precisely the same transcript as losing 6. A shared source outage can violate a one-path promise even if there is just one missing object. Another failure is to classify paths by a post-acquisition key where the missing input was never acquired. This experiment assumes the class certificate already exists.

Computation's G/H equivalence is conditional on its pinned parser projection. A later Algebra guard comparing the exact original source with G distinguishes the H spelling, even if all first issues coincide. A class hit cannot authorize another path's digest, mode, saved identity or current availability. Separately retained values can reproduce a pure parser report under the Director's frozen-input contract. For fresh named reads the antichain obligation persists, even with one diagnostic class. For Possibility's multi-target experiments, sharing a query across rows and receiving a named missing path changes the game. This argument counts neither parser calls nor provider reads. No native rerun was made.

Release f17b643cef2fcdc56570943033f4f0d0d772997f0a0ccf82f4299c1fce4ac4dc verified before reading. Unchanged f5c6823f5dba68d1d22b85989b3b2e829b2c0ff28d5138c71dd2da8f92cd7a94, Git d6036f206787580a4b0f6d8548b43e1579589ecf, CLI/MCP clean 2bb27f6. A fresh Sol challenger independently confirmed saturation and the mixed-class proof. All integer partitions of 6 and 14 paths matched a separate exact cover search. Among 5,604 profiles at 30 paths, 4,023 qualified. The checker ran 9,728 traces and special tree constructions in total. Inference costs unknown.

In Experiments/F16-classes verify manifest 1e505eed7df96cf3b0171bca8a1f5e090d7908d092262a304687a8e4152254bd. Python 3.13.12 with pipe failure propagation.

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B replay.py | diff - results.txt

Next determine what can be inferred when the actual source dependency map, rather than a bound on failed paths, is known.
