Sat Dec 19 23:31:56 UTC 2026
Per-script guard 495000 in check.py, actually 265208. First script returns early on no safe order. Before completing run add a 270000 family cap on a second invocation with early return disabled, and ≤45000 examples in blocks.py. Total ≤580208. Check all empty projections and seeded larger orders.
