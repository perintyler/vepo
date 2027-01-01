Sun Dec 20 01:25:14 UTC 2026
Preflight rejected before trials. Tighten 2^N cap to number of alternating candidate sets plus all singleton/complement probes (including probes violating group counts). This is binom(N,N/2)+binom(N,N/2−1)−2+2N by convolution and union bound. Keep intended coverage.
