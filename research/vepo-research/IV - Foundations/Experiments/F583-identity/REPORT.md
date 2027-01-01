# Choosing identities has a quadratic observation cost

Saved a5b72af9cf9de0262daf3da8d8404d04566e2ddc07d6da04543efe14a954b9e6, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 597fa3fd0bbe067167f25009e6906b25771ebdd05d66ed0863a8726de16796cd.

Retain F575 on-support flags R⊆[m] with any dependence. Prior tasks iid. Select named chains S for early checks. The optimal expected surplus per chain minimizes

    L(S) = |S|/m + 5 P(R∩S empty).

Indeed the local lower from F575 holds on every support tape and F582 attains it for each S. This is penalized coverage, related to [optimization from structured samples](https://arxiv.org/pdf/2007.02738). Here each individual flag inspected during training is charged. For sufficiently small expected regret tolerance ε, minimax training costs are Θ(m/ε²) full tasks and Θ(m²/ε²) individual observations. The latter lower bound allows choosing tasks and sites adaptively. No computation bound is imposed on the fitter.

## Upper and lower

Estimate each of the 2^m miss probabilities from independent fully observed tasks and minimize the empirical loss. Bounded concentration and integration of a union bound give expected regret O(√(m/N)) after N tasks. One task costs m.

For even m, independently orient each pair of sites uniformly at random once for the population. Put probability (1+δ)/(5m) and (1−δ)/(5m) on the two singletons of each pair, in that order by orientation, with 0<δ≤1/2. Put the remaining 4/5 mass on no hits. The optimum H selects the high sites. Excess is δ|S△H|/m. Every uniform-size choice costs 5 and loses δ/2. Any count-only uniform panel, regardless of width, hides all orientations. For odd m add one inert site, using the same denominator and adjusting the empty atom.

Compare each transcript to the common δ=0 law. Fix the learner's coins. Until a flag is found on a task, a fresh active-site query on it has conditional probability p_j/D for D=1−sum of previously excluded atom probabilities. The same task's queried zeros are the only constraints because, given the population orientation, observed constraints factor across tasks even under adaptive interleaving. After a flag all remaining replies are fixed, as are repeats. We have D≥4/5. The baseline probability q lies in [1/(5m),1/(4m)] and |p_j/D−q|≤5δ/(16m), since the denominator moves by at most δ/5. The Bernoulli divergence is bounded by the squared difference divided by q(1−q), hence ≤δ²/m. Chain rule up to any truncation and a limit give mutual information at most δ² B/m for expected total observations B under the prior.

Decode each pair from a singleton selection, guessing fairly on ties. Its error probability equals half the expected membership mistakes. For δ=8ε and ε≤1/16, regret ≤ε gives average pair error ≤1/4 even allowing an inert last site for m≥2. Binary conditional entropy and concavity force Ω(m) information, proving the lower. Sol supplied an independent neighboring-pair argument at fixed gap.

Python3.13.12 -B -P offline.py with saved research/foundations on PYTHONPATH checks F582 price, exact regret and conditional information bounds on all excluded subsets for m=2,4,6 and two gaps. 307008 inclusive units. Inference unknown. Next change what an observation can report. Can a bounded pooled test recover this cost without sacrificing arbitrary-input correctness?
