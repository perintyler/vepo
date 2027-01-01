# A repeated workload can require different decisions every period

The identical-middle restriction in ramp237 can strictly lose. Results there using the checked dual remain valid. This is a constructed ideal model, with no claim that a particular source revision realizes these gains. The issue is how large a time representation exact solvers might need, in contrast to the tested successful periodic [max-plus](https://pubsonline.informs.org/doi/10.1287/moor.24.2.414) compression.

## Three files, height two

Use unit-size files 0,1,2. File 1 requires both others. The price per changed file is 7. Repeat these three modular gain rows four times.

    −6  −84   −6
   −90   92   84
    84   92  −90

Exact unrestricted gain is 592 versus 591 with identical interior copies. The time-expanded cut, three-period quotient and independent DP over all five ideals agreed. The generic construction in wires238.py uses d alternating lower and upper elements on a path. File i is active on phases i and i+1 modulo 3, otherwise pin lower elements on and upper off. A dominant modular penalty enforces equality of adjacent elements in their common active phase using the existing implication. With fee w=2d+1, a penalty of 4wd exceeds any gain from violating the pin or equality at one time, since all can be restored together with at most 2wd edge cost and d(w+1) unary cost change. Base active gains 1−w on lower and 1+w on upper cancel the switch against each adjacent inactive pin up to constants. At the left end a missing pin on file zero biases that first chain toward zero. Its 2d active copies together earn less than one switch. The following chain starting three positions later has no missing pin on the tested horizons and prefers one. This propagates different values into the interior. Tested through d=30, N=24. No minimality claimed.

## All periods distinct with small coefficients

Sol supplied the six-file four-period seed. Generalize to N≥2 periods and d=2(N−1) files numbered from one. File i implies file i+1. Switching fee one. Odd files have phase gains (−2,2,0) and even ones (0,−2,2). For each file let s_t be +1 at phase one for odd files or phase two for even files, −1 elsewhere. Its contribution to d minus total gain equals

    x_1 + (1−x_{3N}) + sum_t [ |x_t−x_{t+1}| + s_t (x_t−x_{t+1}) ]

where t runs over actual edges. Thus start off, end on and satisfy inclusion forward on positive edges and backward on negative ones. This suffices and is necessary to achieve d.

Propagate the final inclusion downward and backward. Odd file 2j−1 first becomes required at time 3(N−j)+2, even 2j at 3(N−j). Indeed within a file propagation backward stops just after the preceding positive edge. Passing to the next file moves that stopping point by two steps then one alternately. Forward travel from the resulting suffix cannot reach earlier times. The bottom stops at time 3, so this optimum is feasible. At phase two of any earlier period, inclusion of odd file 2j−1 would propagate by the same downward and backward rules to time one by the bottom, contradicting the required start. To see the endpoint case, shifting the suffix start one period earlier shifts the bottom stop from time 3 to time 0, truncated to time 1. Consequently the phase-two bits of the odd files separate all N periods in every optimum.

Checked exact values and implication witnesses at N=4,5,6,7,8,10. At N=10 the true gain 18 contrasts with quotient gain 6. Independent ideal DP through N=8 and the three-file case took 46300 scalar transitions. This lower bound on distinct periods allows other compact encodings, including the staircase just proved. The proposed blind search was unnecessary after both constructions.

Private 042d04a3a9b2788831208baf05e3172d7bb56e9d72c75fef9937196e5dae1991. From Slot set E here and run bash "$E/replay.sh". Passed with eba1855d1a08ec6555e66ca4ec43a0af4f83169d05ece4034ccf64fb2a105531. Next investigate whether a fixed order can carry periodic dependencies over an arbitrarily long horizon by connecting the active phases cyclically.
