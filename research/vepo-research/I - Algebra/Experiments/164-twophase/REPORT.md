# The sharp work price of eight rounds is two

Use the atomic guarded language and logical parallel rounds of EIGHT.md. For every executable plan there is a polynomial construction using at most twice minimum serial work in at most eight rounds, seven if there are no optional inputs. Neither uniform factor can be reduced below two at its respective deadline, even allowing an additive constant. This sharpens EIGHT.md's factor three. In contrast to a schedule of a fixed computation as in classical [work and time analysis](https://maths-people.anu.edu.au/~brent/pd/rpb022.pdf), both algorithms and lower bound range over alternative words with precisely the same partial function.

## An optimal division into two groups

Suppose all endpoints are strict descendants and at least two roots are available. Divide the roots into nonempty early and late groups. Keep two parking areas, one under an early root and one under a late root, using fresh private children as in EIGHT.md.

1. Move only survivors originating in early regions into late parking. Clear discarded inputs in parallel, including a second layer for optional deletes if necessary.
2. Probe all early roots by a put and delete.
3. Move every survivor once. Its source is in a late region, either untouched or parked. Its destination is the final slot if in an early region, otherwise early parking.
4. Probe all late roots.
5. Install all remaining outputs.

The middle layer moves from late to early across disjoint antichains. Previously parked names do not conflict with proper endpoints. This uses at most eight rounds. With k survivors the number of moves is

    k + early sources + late destinations.

Place a root early exactly when it has fewer sources than destinations. When all counts tie choose any proper nonempty division. Since the totals agree, any nontied instance has both signs. This minimizes the expression over divisions, yielding 2k minus half the sum of absolute imbalances. In particular every one-way transfer can be direct.

## Mixed cases and proof of factor two

A root with an optional input and constant output can be handled by one independent ANY overwrite. Remove all such roots, except retain one if removal would leave a single root with two or more survivors. That exception forces every equivalent word to use at least one such root as storage. At the remaining root's occupancy at least one survivor must be elsewhere. The optional root used cannot keep its first installation permanently. Which optional root serves this purpose is immaterial. Disjoint overwrites share the first round.

Apply the strict construction above to the remainder if applicable. Otherwise use EIGHT.md's single anchor, single root or no-survivor construction. Each spends at most two moves per survivor and probes only roots without a root-level endpoint. The overall success domain follows from the root probes and guarded endpoint tests. Recompilation verifies every witness.

Write E = n+m+2h for input and output slots and twice the number of roots with neither endpoint at the root itself. Let u be the number of optional inputs remaining after removal. By the argument above and the need to clear strict slots, any script has at least u optional first writes that do not persist as final output. In particular an optional input with a final reference cannot establish that unknown via a put. EIGHT.md's paired-event bound gives W* ≥ E/2 + u. Our construction costs at most E+u, since only retained optionals need an additional setup. Thus W ≤ 2W*. Splitting layers for p workers gives depth at most 7+ceil(2W*/p).

## Lower bound across all implementations

Use r ≥ 2 roots in a directed cycle. Each has M ≥ 2 required unknowns on strict children destined for strict children of the next root. Add two discarded optional child inputs per root. Let k = rM. Track k distinct fresh survivor values. Under an eight-round deadline select one uninterrupted root occupancy per region. Its arrival a must be in rounds 3 through 6. Both optional slots must first receive an ANY put. Both cannot be cleared in the same round that installs the root. After root arrival there must be a release and a separate round for at least one of the M outputs. Without optionals at deadline seven the window is 2 through 5, with the same argument shifted one round earlier.

Consider the eight-round case. A direct transfer from a region with selected arrival x to one with selected arrival y must move strictly before x and no earlier than y+2. Thus x=6 and y=3. If x≤5 and y≥4, even a two-move transfer must enter parking by round 4 and leave no earlier than round 6. It crosses the chosen occupancy of its parking region or one of the two actions opening and closing that occupation. Indeed an earlier occupation releases no earlier than 4, while a later one starts no later than 6. Strict parking underneath is impossible including simultaneous entry or departure. Parking at the root itself is possible only for the selected occupant. This allows at most r exceptional tokens.

Let D count cyclic links of type 6 to 3 and B count links with x≤5 and y≥4. Inclusion-exclusion gives B−D equal to the number of roots with intermediate arrival times. Relative to two moves per token at most MD are saved and at least MB−r added. Every deadline-feasible algorithm thus needs at least 2k−r moves alone.

In contrast, serially clear optionals, park the last region's values under the first and probe the last region. Work down the cycle in decreasing order, transferring each group directly into its already probed destination and probing its vacated region. Before probing the first, move its parked guests to fresh children in the last region. Install them after that probe. This costs k+2M+6r edits with optionals or k+2M+2r without. Taking both r and M to infinity proves sharpness.

## Evidence

Run python3.13 -B -m unittest test_twophase. On 6,434 feasible tiny plans this construction took 42,486 edits versus 44,066 for EIGHT.md and 29,592 exact optimal. Every ratio was at most two, with 274 equalities. All 1,001 three-transfer graphs over two through four roots agreed with exhaustive divisions. A separate timing relaxation checked 10,912 cyclic arrival assignments at the two deadlines.

With synthetic groups of names from Git d6036f206787580a4b0f6d8548b43e1579589ecf, 40 regions and 40 values each gave a 3,160-move deadline lower bound. With optionals the construction used 3,440 edits and the serial witness 1,920. Without optionals these were 3,280 and 1,760. Sending all 425 files one way instead used 429 edits in five rounds versus the previous 1,279 edits. All comparisons are logical counts, with no native execution claim.

Sat Dec 19 21:13:52 UTC 2026 parent 54a6550681ef9e96dbd7c6da50a7fb60c4e4242f6e91af17db61ebd2065849b9 new 2931ea74e8eefd1a1a771b9550ce2b6d85f3215cedb7855c8fb4201f79272625 op 3386. Clean CLI MCP 2bb27f6. Verified 415 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 434 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol twophase_review and depth_price confirmed construction and timing conditional. Next multilevel deadlines.

Evidence manifest SHA-256 357ac14631ded66f57acec6298748e7c5c55838ea5a5db200daedac255bb2257.
