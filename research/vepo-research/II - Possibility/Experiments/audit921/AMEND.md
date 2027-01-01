Mon Dec 21 08:52:48 UTC 2026
First run charged the standalone midpoint Grounded.verify call in addition to the route boundaries. Separate the standalone parse and require exactly one such call. Apply independent intersection checks inside the per-boundary loop including the midpoint once.
