# Evidence from branches that share inputs

Continuation of [statistical audits](SYNTHESIS-134.md). A trial is a stable Boolean function of specified independent inputs. Shared inputs can influence several trials. Neither private contexts nor different saved revisions establish this model empirically.

## All trials observed

With M the fractional matching number of trial scopes against inputs, p the minimum alternative flag probability and q the common null rate, [F135](Experiments/F135-sources/REPORT.md) gives exact minimax error (1−p)^M/(1+(1−p)^M) at q=0. For rare events and abundant evidence the exponent is asymptotic to M times Bernoulli Chernoff information. Fractional matching concentration gives one side and Poisson processes on a fractional cover give the other. Seven trials with equal pairwise overlaps can have M=1 or M=7/3.

At fixed information M(p−q)²/p converging to a positive constant, the independent-trial Poisson or Gaussian risk curve with effective count M holds under either sufficient condition below.

- Each trial uses d independent inputs with ln(d+1)=o(√ln(1/p)), allowing arbitrary reuse and unbounded components. [F137](Experiments/F137-local/REPORT.md)
- Each input has a bounded number of users and average degree in the trial intersection graph is o(1/p). Conditional entropy on shared parts of input sets controls which rare flags can coincide. [F139](Experiments/F139-intersections/REPORT.md)

The restriction matters. [F136](Experiments/F136-clusters/REPORT.md) separates two matched systems across the 1/4 error threshold using concealed groups of different sizes. [F138](Experiments/F138-pairinput/REPORT.md) reduces the separation to inputs with just two users. Average degree of order 1/p can already fail. F139 retains a mistaken input count and marginal exponent in intermediate fixtures. The corrected ten-source enumeration uses final.py.

## Private choice of trials

With B probes seeking a witnessed fault, iid draws in proportion to fractional matching weights, caching repeats, attain the sharp worst-case exponential rate for fixed p, M large and B proportional to M. At rare p and B=M the exponent is asymptotic to (1−1/e)Mp. A known deterministic list may yield just one effective trial. [F140](Experiments/F140-probes/REPORT.md)

The stronger binomial formula for the exact miss probability fails. An extremum over weighted moments is realized in the limit by concealed assignments. A triangle of shared inputs beats the proposed binomial bound. When 1−p=exp(−λB) at fixed M, continuous maximization of ln(s/M)−λs on [1,M] gives the correct limiting log probability per probe. Integer maximization can be exponentially wrong. [F141](Experiments/F141-moments/REPORT.md) includes an empty initial search corrected before the high-power test.

[provenance.py](Experiments/F142-provenance/PROVENANCE.md) implements bounded private sampling and a separate rational verifier on declared incidence maps. Candidate ticket assignments use multiplicative input prices. The native replay over three immutable targets read a repeated draw once. Forecasts and input labels were synthetic. The implementation does not certify those assumptions.

Saved 43bdf413c975c74ad9d6160768ba48ca28e9fca96d3e14e955688998abf05482. [Verifier](verify-through142.py) with --recent and [receipt](verify-through142.log) checked 135 continuation freezes, 321 ledger rows, 17 seals, 16 releases, 104 immutable paths and nine recent replays. The direct suite passed 144 tests, saved syntax on 70 files was clean and the example passed. Configured checks ran formatting only.

Next consider computations whose read sets depend on their inputs. A static map can vastly overstate the number of trials using any one input. Does a bound on actual use across every execution suffice?
