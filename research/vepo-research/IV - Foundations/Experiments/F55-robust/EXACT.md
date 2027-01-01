Sat Dec 19 12:15:39 UTC 2026
# Exact arithmetic amendment
At m=3, δ=4/5 the capped shift min(m−1,δm) returned an int and final division produced a float 0.4444444444444444 unequal to exact 4/9. The diagnostic confirmed the same at δ=9/10. Use Fraction cap, charge 8000 for original failure and diagnostic. Preserve initial code and output. No threshold change.
