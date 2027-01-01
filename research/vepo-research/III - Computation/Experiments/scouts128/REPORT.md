# The price of a vector request budget

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Use mandatory127, n,p positive, all subsets of row gates and healthy paths possible, D known but arbitrary, private outcomes compulsory exactly on active healthy D cells. Require every singleton report. Let C be the minimum position certificate for the snapshot. Each vector requests one path in a chosen nonempty subset of rows. Deterministic causal policies must use at most p+k calls for 0≤k≤p−1. This is a round constraint on the two-sided acquisition problem in mandatory127. Unlike [stochastic matching under patience constraints](https://www.cs.toronto.edu/~bor/Papers/stochastic-matching.pdf), a healthy observation may require every other incident result.

## Exact worst-case additive excess

Over all layouts D, even when the planner knows D, the sharp worst case is

    min(n(p−1), (p−k)(n−1)).

Use a first column on all rows. Stop if none active. Order the remaining columns by decreasing active D degree. For a positive degree use an active sensitive representative, otherwise any active representative. While spare calls remain, probe this representative alone. If the file is healthy acquire all outstanding active private cells in one follow-up if necessary. Only a follow-up consumes a spare. When none remain ask all active sensitive rows at once per column, or one active row if none are sensitive.

Write a for active count, E for compulsory positions, G for columns with none. For a>0, C≥n−a+|E|+G. The first vector uses at most a−1 positions beyond its corresponding terms. Scouted columns have no excess over these terms. If any positive waste remains after spending all spares, at most p−1−k columns contribute it, at most a−1 each. Also total positions are at most np and C≥n.

For the lower bound take D complete and all gates active. On each new path declare it unhealthy if first requested at all rows, and healthy otherwise. This fixes a consistent snapshot for each policy. Every path costs n positions. Each of h healthy paths needs a further request, so h≤k. If h>0 then C=p+h(n−1). If h=0 then C=max(n,p). This proves the formula. All-failure alone need not be hard when spare calls can be recycled.

## Multiplicative result

Put L=np/max(n,p+k(n−1)). The same adversary forces at least L. At k=0 this is exact by full coverage and C≥max(n,p) whenever a>0. For k>0 the optimal worst factor is between L and L+1, and **equals L when p(p−1−k)≥k(n−1)**.

Let x be the maximum positive active degree minus one among columns with speculative waste after spares run out, zero without such waste. Then 0≤x≤n−1 and C≥p+kx, as each follow-up column has at least x+1 mandatory cells. The first column contributes at most (n−1)/C≤1 to relative excess, and the rest at most (p−1−k)x/(p+kx), increasing and bounded by L−1. For exactness, bound total relative excess by

    (n−1+(p−1−k)x)/(p+kx).

Under the displayed condition this is nondecreasing. At n−1 it equals L−1. Sol independently derived the additive formula and within-one multiplicative estimate. For growing n and p the lower and upper bounds force and suffice with k of order p to obtain a universal constant factor. The bound permits a fixed positive fraction of p. It says nothing about latency or the costs of learning the dependencies.

## Evidence

Python 3.13.12. Run nice -n 15 python3.13 -B test.py and game.py separately. Test enumerates sorted row multisets for p=1,2,3,4 and n through 6,6,4,2 respectively with all gates, health bits and k. 255,488 cases, 1,497,158 submitted positions vs 1,328,011 certificates and 2,749,176 full vectors. 702,368 calls, 2,711 positive exact worst-excess hits. The independent minimax enumerates nonrepeating vector subsets, separates distinguishable worlds and tests all compulsory observations. Separate minima for additive and multiplicative objectives over 74 layouts and all k, 50,803 states, 96,046 branches. All universal additive predictions and applicable exact ratios matched. For n=3,p=2,k=1 the actual worst factor 5/3 exceeds L=3/2. Next engineer dense guarded replacements and compare warm native requests, calibration overhead and the adversarial saturation pattern.
Evidence manifest SHA-256 b16c5ed32737d2325f61865ac587fab414be8ef78644cf8e0aeef70d71db83ad.
