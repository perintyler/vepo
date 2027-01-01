# Exact mixture laws from open window endpoints

Saved 77d9f14623a274940e42971d413a6298cd9035b1aabfc4300c09a58939fda1af, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 52455e435034dbecad4c0abd44ca0c21ba4f95d8f9c80ab5b635a6bda8ff426f.

For b windows attaining F600 saturation with suffix capacity C, let S_W(b) be the largest number with length at most 2C when all lengths are at most WC. For b≥b₀ we have S_W(b+p)=S_W(b)+g, with these exact parameters.

| W | b₀ | p | g | limiting fraction |
|---|---|---|---|---|
|3|4|1|0|0|
|4|4|1|0|0|
|5|5|5|2|2/5|
|6|5|4|2|1/2|
|7|8|7|4|4/7|
|8|9|5|3|3/5|
|9|9|3|2|2/3|

Beyond nine F600 gives the exact count floor(2b/3) for b≥3. The simple total-span bound is strict at four and eight. For instance S₄(b)=2 for every b≥2 but span five permits a positive density. Sol independently derived all seven limiting values and supplied constructions.

## Finite certificate

Follow [connected chord diagrams](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v26i4p37/pdf/) from F600. At the next event keep the ordered ages of opens (oldest first), and their connected components under crossings known so far. Ages are distinct in 1..W. Initially one opens at age one. Opening appends a singleton. Closing an open creates edges to all later opens, merging its component with the suffix. Thus components remain contiguous, recorded by one start flag per open. A disappearing component can never connect later, so the last open cannot close if alone in its component, except on final termination with only one open total. Expire states exceeding W. Reward one exactly when closing at age two.

Let V_t give the largest accumulated reward at each reachable state after t further events past the initial opening. We compute each next vector by maximum over incoming edges with their rewards. The finite test in period.py checks equality of supports and V_(t+2p)=V_t+g component by component for t=2b₀−2. The transition commutes with a constant shift. Equality therefore holds indefinitely, including after applying the final close to singleton states. This gives exact recurrences from integer operations. The [cycle mean](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1977/Archive/ERL-m-77-47.pdf) viewpoint motivated the search. We need no assumption of eventual periodicity.

## Independent check

Remove all short leaves and mark the core endpoints each enclosed. With n core chords and s marks the original spans of core chords sum to at least 3n−2+3s−4. Indeed the number covering a cut is positive and has the cut's parity, hence at least one on odd cuts and two on even ones. Each mark enlarges both adjacent cuts by one position, giving at least three extra except at the two extremes. Thus the limiting fraction is at most (W−3)/W. To attain the table take a crossing path on n chords and mark endpoint pairs (2i,2i+1) by the periodic strings in review.md, leaving the first and last few pairs blank. For consecutive pairs ab,cd the corresponding core span is 3+a+2b+2c+d. Replace marked endpoints by the short-leaf gadget of F600. This gives the stated densities. At four and eight the finite certificate supplies the stronger bounds.

Python3.13.12 -B period.py regenerates the transition counts of offline.py and verifies the shifts. At W=9 there are 955 reachable states and 2379 nonterminal transitions. 1480200 inclusive allowance for the initial count and two augmented passes. Inference unknown. Next connect window probes to change-point localization with a price for distinct snapshots.
