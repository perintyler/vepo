2026-12-19T16:23:45Z
# Tradeoff of mask visits and transition count

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Define M as total query stops, repeats included, on a universal ordered mask tour starting and ending all present. For fixed d=2 or 3 and M≥C log n, predict optimal changes up to absolute factors n max{1,log n/log(1+M/log n)} via sparse column codes and q-ary grouping. At fixed d≥4 predict Θ(n log n) uniformly. Seek deterministic reproducible construction, explicit constants and probe accounting. Refute on missed trace, exceeded visit budget, hidden transitions or mistaken lower bound. Two Python passes plus one repair, ≤500000 generated configurations, ≤3000000 changes and ≤5000000 triple-group checks per pass. No native work.
