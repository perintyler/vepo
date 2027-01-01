# Independent challenge to local rejoining

2026-12-19T14:17:59Z

Paper audit of local67's plan against piece65's certificate. Inference cost unknown. No builds, execution or empirical measurements.

## Soundness is conditional on the call boundary

Fix a call reached on a certified prefix. For every retained count and permissible arrangement, the prefix must establish a corresponding call-entry state. Replay must account for every read in that state. In particular, each operand used by an alternate internal branch must be invariant or correctly translated from the anchor, even if the anchor branch never read it. Arithmetic and support checks must cover each newly reached operation over its certified interval. A shared stack at the anchor gives only one concrete entry state.

If the call terminates and its entire observable effect is its Boolean, certify each adjacent interval against the corresponding entry states. A connected union of such intervals with the anchor Boolean preserves the call's observable effect. The unchanged caller continuation then starts from the corresponding post-call state at each weight. Induction over the remaining caller operations establishes the same projected diagnostic under piece65's inherited guards. Here the same projection rule may yield different coordinates by weight. A replay budget may curtail the union, with certification covering only the intervals actually proved. The argument gives a sufficient condition and leaves the pinned C implementation's purity and read model to be established.

Two counts suffice to break either boundary condition. On counts 0 and 1, a helper can set a caller-visible flag to whether the count is 1 and return true at both counts. If the caller uses the flag to choose the diagnostic, equal returns allow a false join. Even a read-only helper returning whether a cached entry field is zero breaks the join if that field follows the count and replay reuses the anchor's zero. Three counts suffice to break endpoint-only certification. Returning whether the count differs from 1 gives equal endpoint returns with a different middle return.

## An advantage is possible in the certificate model

Consider an abstract family with counts 0 through m. Every full parse visits m read-only Boolean calls in fixed order. Call i, for 1 through m, branches on k < i and returns true on both branches. The branch is recorded in the internal transcript. All outward calls return true and the final projection is constant. Adjacent counts have distinct complete transcripts, so piece65 needs m+1 singleton anchors and executes Θ(m²) calls across them. At anchor 0 each call has just one neighboring transcript interval to certify. Local rejoining with one additional replay per site certifies the entire domain with one global anchor and Θ(m) calls, assuming constant work to derive a boundary and replay either branch. This count excludes input authentication and per-request output, which both methods still owe. It compares these certificate procedures and imposes no lower bound on methods that exploit the projected output directly.

For a fixed caller path with s local sites and at most B additional certified pieces per site, a contiguous retained component can contain at most 1+sB complete transcript runs when all other predicates remain fixed. Every internal transcript boundary comes from a piece boundary at one of those sites. With both s and B bounded, this gives at most a constant-factor reduction in this comparison. The example grows s while keeping B at one. Whether the pinned parser realizes useful growth or even one saving on the twelve contexts remains open.
