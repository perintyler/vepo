Sat Dec 19 13:11:22 UTC 2026
# Validation
Python3.13 -B deterministic seed 69. 300 jobs m=2..12 with random signed exact costs and bounded bands. Check both methods against latent table and direct four-value arithmetic, exact schedule tightness through m=32 and all disjoint mask combinations through m=8 on the tight threshold. Pre-reserve 300*250 oracle and witness checks, 20000 threshold and schedule checks, 30000 direct tests, 55000 for corrections. Total 180000 structural checks, no timings.
