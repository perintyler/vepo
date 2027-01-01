# Exact simultaneous prices for two min-plus terms

Each author simultaneously sends one deterministic signal based on private integer route prices. Each selects **its own** route given its own information and the other's signal. Together the routes must minimize a_i + b_j + C_ij. Neither needs to learn the joint answer or its cost.

Assume C_ij = r_i + s_j + min(x_i,y_j) for integer weights with both minima zero and both maxima D. For m = ceil((D+1)/2) the componentwise minimal alphabet sizes are

* (m,m) for D even or D=1
* (m,m+1) and (m+1,m) for odd D≥3.

This covers any sum in the min-plus sense of two integer outer products. Collect the second product as offsets and express the difference to the first as x_i−y_j, absorbing −y_j into the column offsets. If the weight intervals are disjoint the matrix is additive. Otherwise clip both sets to their common interval. Raising a low weight only adds a constant to its entire row or column, which its offset absorbs. Lowering a high weight leaves all minima unchanged. Shift the common lower endpoint to zero. The implementation tries each anchor row and column and subtracts their additive contributions. At a zero-weight pair the resulting core is min(x_i,y_j), so row and column maxima recover the weights. It verifies reconstruction. Conversely any accepted core has a zero row and column and therefore nonnegative weights with minimum zero and identical maxima. D is the largest absolute alternating rectangular sum, attained by the endpoints, since any difference between two rows of the core ranges within an interval of length D.

## Protocol

Add the offsets to private prices. Each side finds its best free route and best route paying its own weight. Let u,v in [0,D] be the two local increases in minimum cost. Globally the optimum is the sum of the free minima plus min(u,v), by interchanging minima. The left author sends floor(u/2), the right sends ceil(v/2). If the left signal is strictly smaller, the left author pays and the right takes the free choice. Otherwise reverse roles. Indeed u<v implies strict signal order and u>v implies weak reverse order. Both resolve ties consistently. Swapping the rounding conventions and roles exchanges alphabet sizes. For D≤1 a free minimizer breaking ties by minimum weight simultaneously minimizes the paid cost since a strict private cost gap is at least one. No signals are needed.

## Necessity

Restrict to one endpoint of each kind per side and price other choices out. Give the zero-weight routes private costs u,v in 0..D after offsets and the high-weight routes cost zero. The joint costs in binary order are u+v, u, v, D. Sender values separated by at least two force opposite receiver choices at an intermediate value, hence different signals. Each block contains at most two consecutive values.

When D is odd, meeting the lower bound on both sides forces identical pairings from {0,1} onward. At (1,1) each side sees the same signal as if the other input were zero. Against zero it must take its high-weight route. But jointly that costs D instead of one for D≥3. This is the obstruction identified independently on the binary problem by Sol parallel269.

## Evidence

Run python3.13 -B -m unittest test_stagger. For D through five an oracle enumerated all partitions at or below m on both sides, checking all local answer functions as needed per block pair. Blocks can be solved independently since each author knows both signals. Across 3,466 distinct block tests, simultaneous minima failed exactly at three and five. Exhaustive private prices in −1..2 on 91 generated 3×3 cases yielded 372,736 optimal choices.

On the two interacting windows from Git 264 mode zero the extracted D is seven. The 25 routes have weights zero except one seven. The six have weights 2,2,7,7,1,0. The exact simultaneous cost is five fixed-width bits (two plus three) versus eight for raw route indices. Both directions succeeded on 1,024 seeded prices each. Only six message pairs appeared in the first orientation, so added endpoint witnesses for all 64 pairs of increases per orientation and exercised all 20 signal pairs. This optimizes the stated coordination objective. It gives no timing claim or confidentiality guarantee.

In a sequential protocol the first author can send the same two bits and the second can return a single bit indicating who pays. Is even this three-bit total optimal if arbitrary interaction is allowed?

Sun Dec 20 03:27:27 UTC 2026 parent bf4f2c75b89000e6bed84602327680d965cba41744d0fd81709e82e7d8128128 new 6e78d1b8dc21671d3dfc95d87379a723c082c368ddf043ebcdda344d4f189d7f op 3561. Clean CLI MCP 2bb27f6. Verified 730 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 754 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol parallel269 proved the binary obstruction. panel.py reads 264. Next optimal interaction across many problems.

Evidence manifest SHA-256 d107a474641be0ff2260a8fbf315c56706217744a46c13ad400e241dcad6e4b9.
