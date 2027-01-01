# A complete success curve without the decision tree

Saved e08e828670dce2caf41ca603853721bf2383dea2568079f44330dce30148250a from 72cf89dba1407f6d23dc1d395ffc4f569c39dbc54b7a6fb51792410085908543, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence c0584cd9ba89725fff432a317f2db2367fb68d4041f164445b37f2605a6b6e9f. New research/foundations/probe_curve.py, test_probe_curve.py and PROBE_CURVE.md. Explicit positive integer weights, independent investigations, noiseless unit-cost equality tests, single final guess of the entire vector. See F368–369 for priority assumptions.

The greedy order follows a fixed list built on all negative responses, skipping solved coordinates. Removing a coordinate on a hit preserves the relative order chosen among the others by deterministic tie breaking. Number candidate ranks from zero. At a list position testing coordinate i after t_i previous tests of it, the next candidate newly becomes the correct default on a miss. For each other j with t_j previous tests, form the polynomial

    Σ_{s=1}^{t_j} w_(j,s−1) z^s + w_(j,t_j) z^t_j.

The terms represent an earlier hit or a correct surviving leader. Multiply the factors and scale by w_(i,t_i+1) z^(t_i+1). The coefficient at degree k counts exactly the mass first solved at the kth executed probe. Once a leader is correct, a test of it can only confirm it. Hence the initial leader mass plus cumulative gains gives the exact success curve. Sol curve370 confirmed this reasoning. Direct polynomial multiplication takes at most cubic arithmetic in total candidate count. Bit operations cost extra.

The implementation also gives a second guarantee for arbitrary weights. Replacing every successive ratio by its suffix maximum keeps sorted order, dominates each weight with fixed leading term and gives log-concavity. F369 solves this majorant optimally. Its unnormalized solved mass bounds every original policy. Normalize using the original mass, cap at one. This is an application of [probability ordered guessing](https://mural.maynoothuniversity.ie/id/eprint/1462/1/MaloneGuessworkIEEE.pdf) to the interleaved full-vector objective.

## Verification

Named sync and saved reads confirmed bytes, nonexecutable modes and full ID. Configured vepo check using the three changed files ran formatting only. python3.13 -B -m unittest discover -s research/foundations -v passed 338 tests. Guide passed. vepo syntax clean across 136 Python paths.

From the Slot, PYTHONPATH="$PWD/research/foundations" python3.13 -B -P /absolute/path/to/offline.py with this experiment's adapter reproduces first.txt. Explicit hidden-vector simulation and unrestricted Bellman optimization on 1520 portfolios, 7500 budgets. Every exact score and upper inequality held. Greedy lost at 322 budgets. Upper bound tight at 6028 budgets including all 4352 log-concave settings. Python3.13.12, 323566 units including replay. Inference unknown. Next ask when the probability of recovering all changes jumps from negligible to near one for many investigations.
