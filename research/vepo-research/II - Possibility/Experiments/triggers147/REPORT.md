# Boundary search with exact costs of first activations

All five grouped optima left for this test are certified. This closes the four totals still open after ideal146, and matches its independent ideal DP on 402. Repeated best insertion already reached these five witnesses. The benefit here is an optimality proof under the finest lexical grouping, spelling cache and precedence model of integrity144 and precedence145.

|Pair|Peak|Total|Boundary cases|Prefix states|Unpruned tails|Tails solved|Local table states|
|---|---:|---:|---:|---:|---:|---:|---:|
|402|1411|20169|8|5|24|2|221250|
|513|1220|15216|8|117|192|6|4424|
|604|1410|31610|64|1148|1296|58|3528|
|615|1295|24517|64|1012|1296|53|3526|
|021|2360|95797|64|10630|10368|55|2346|

For each surviving tight edge with predecessor set X, optimize the reversed suffix by ordered blocks. On the forward side remove every old support with weight above one quarter of the peak, at most two here. These terms charge weight on first contact and every subsequent prefix. The remainder is still submodular, though possibly signed. Optimize its total independently on X. As with [additive search bounds](https://arxiv.org/abs/1107.0050), the sum of independent minima lower-bounds every combined cost. Here another component is solved analytically.

For two projected masks A,B with weights u,v, the least activation cost through X is

    u |A| + v |B| + min(u |B minus A|, v |A minus B|).

If A starts first, its charge lasts at least the size of the union, and B lasts at least its size. Placing all outsiders then A-only then B realizes these lengths. Reverse the argument if B starts first. The expression also handles simultaneous starts, empty masks and containment. Conditional on visiting prefix S, charge this formula restricted to S, all previously activated weights for every remaining step, and the same formula on the remainder for unactivated weights. Checked all 2540 prefix minima against permutations of 70 seeded instances.

Discard any prefix whose conditional lower bound reaches the incumbent. Otherwise for each prefix set keep the best admissible cost reaching it, extending only by legal and peak-feasible choices. Once every relevant heavy term has fired, solve the remaining unrestricted tail exactly using engine138's ordered blocks on the original lifted function. This estimates a lower bound even if the reverse or tail witness exceeds peak. Acceptance requires an actual feasible order attaining the bound. Here no relaxed challenger beats the incumbent. Every incumbent was checked against original group masks, original file costs in precedence145 and the candidate peak. The peak lower certificate is from precedence145 and ideal146. No enumeration of individual programs.

Unpruned counts are topological prefix stopping states without peak or cost pruning, counted separately per boundary. On 021 the proof charged 8576269 score terms plus 2639033 projected terms and 29517 table updates. On 402 local table states exceed strict ideal146 DP states. Sol triggers147 gave a sufficient exchange test by bounding each adjacent swap by extreme marginal differences. Independent relaxation was effective here even when different activations conflict. Three singleton supports with positive weights cannot all start at the last step, illustrating why independent term minima alone are insufficient.

Private c9ab49c6815d1520402d184f59ef91b68f58f78c2a3af75c8e7a839b2c75d195, same sixteen Git controls and finite lexical and spelling models as combined143. From Slot bash "$E/replay.sh" for triggers147 with CPython 3.13.12. Stages exercised separately, wrapper syntax checked. Evidence edaad9b009e42be71a023f83ee68fe239e67303212e2c5414bf05a34ef88b14e. Next implement a direct CLI with fixed-edge proof replay, witness checks and deterministic failure modes.
