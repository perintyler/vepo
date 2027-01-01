2026-12-19T12:37:34Z
Post-review edge extension. The main K=4 model uses d≥2. Unextended functions outside their domain fail on d=0 due to isqrt(d−1). Add degenerate d=0 support in separate kernel with tiny threshold-equality and lane-alias controls plus a reduction check for rational weights. Do not repeat first series, reserve subset 50000 within remaining 359264. No native timings.
