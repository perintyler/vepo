# Trial notes

Plan before inspection. Find a real reversal in Vepo's decision history. Replay it against prior instructions. Compare a simple text search to a scoped interpretation, including at least one unchanged instruction. Check what happens if the new decision is missing or ambiguous. Keep the mapping explicit and treat every inferred obligation as reviewable.

Selected Vepo #52. Inspected both sides before modeling. The pinned parent and child, source locations and old versus new assertions are in sources.txt. Git search found identical refusal calls at lines 105 and 161 and stale README wording at Slot HEAD (search.txt).

Wrote a small decision table and constructed cases. Only the verified matching example overturned the old refusal among the original cases. The explicit discard case needs interpretation of the spec. No attempt to infer author intent from the test change.

Ran preview.py, preview.py --evidence and check.py. Four logic checks passed (checks.txt). The unchanged edit withdrew the replacement recommendations. Missing and contradictory rules led to review. A deliberately weakened rule misclassified an ignored file, as expected. No Vepo builds or product tests ran.
