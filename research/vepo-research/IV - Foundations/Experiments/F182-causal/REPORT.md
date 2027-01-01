# Unlimited feedback on the ternary stencil

Keep the A,B,C reports on offsets 0,1,3 and require all outputs. Without advice and with sequential probes the asymptotic worst price per site is between 3/4 and 4/5. The lower bound comes from disjoint true occurrences. The upper bound below is constructive. My initial attempts to close the interval were inconclusive.

## Four starts and a shift

Sol causal_cover starts with the leftmost unresolved report i. Inspect i+3. Exactly one of i, i+2, i+3 is consistent with this answer alone. Its arguments intersect those of i+1 in one position with different required letters. Read that position. At most one of the two candidates survives. If the surviving candidate is among the three using the first probe, it needs at most one more probe. Charge three for four starts and continue.

If i+1 survives, ensure the position i+4 is inspected next if it has not yet been read. It is required to be C. A mismatch rules out the candidate by the third probe. A match leaves at most four probes total including the others needed for i+1 and it rules out start i+4, permitting an advance by five. Reuse already observed positions. Boundaries cost O(1), including the spanning reports in cyclic words.

## Finite evidence

Run python3.13 -B dp.py. The exact unrestricted open minimax counts at lengths 4 through 11 are 3,3,4,4,6,6,7,7. A state stores each report's remaining arguments, or zero if already settled. For each possible next query, branch on its three letters. Take the minimum of one plus the worst continuation, or use the mean continuation to optimize for independent uniform letters. Costs depend only on unresolved masks. The solver computes costs, so omitting the particular truth value of settled reports is harmless. The short word data do not imply an asymptotic result.

Run reverse.py for a four-start scan with reflected offsets and a three-position frontier. Its excess above three per four starts increased during twelve iterations. Run scan.py and try.py to allow a variable advance after every query on windows of length 4 to 6, in both orientations. Potential iteration using increments of four per query less three per position advanced did not stabilize in the tested horizons. These negative tests cannot rule out larger windows, longer transients or different algorithms. The related [exact string matching literature](https://epubs.siam.org/doi/10.1137/0220063) counts comparisons. Our oracle supplies full ternary letters and the pattern skips a position.

Conservative structural units 236772 for exact DP, 32016+12·32016 for reflected transitions, 8442 for graph construction and 288324 for window tests, within the planned cap. Inference costs unknown. Saved 0e32fb7627a509676a8ce8e10098e1386f7f6e6e7bf3a248d7229ccb4a145d4a, base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edit. EVIDENCE.sha256 digest f9179929dd638109e96ab0fe7e6a136c0b80d5793edcff121aeb882a779b6aba.

Next exploit the conflict graph of residual reports to seek a rigorous sequential recurrence.
