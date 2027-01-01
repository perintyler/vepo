Sun Dec 20 01:06:27 UTC 2026
Draft example failed preflight. Count includes both odd and even rank layers, so 6+8 checks for audit, not 6+6. Same issue in n=8 full audit test, which should reject the 24308-order request. Preserve and correct.
