# When measured uncertainty leaves enough room to prove an interaction

m≥2 compatible changes have stable set cost F(S). Empty, singleton and full costs are supplied. Each reading is an exact rational or a closed interval known to contain the correct value, simultaneously over all requests. An interaction between disjoint teams P,Q is witnessed if the interval for

    F(P∪Q)−F(P)−F(Q)+F(∅)

excludes zero. This needs all four observations and certifies the teams, without locating a particular causal pair. No probabilistic independence of measurement errors is assumed. These are deterministic enclosures. Ordinary marginal confidence levels alone do not give the simultaneous guarantee.

## Sharp margin

For prefixes A_i of the first i changes define, for 1≤a<b≤m,

    D(a,b)=F(A_b)−F(A_a)−Σ_{a<j≤b} [F({j})−F(∅)].

The grand discrepancy is D(1,m). Its lower bound for either chosen sign uses ordinary endpoint arithmetic, with the baseline collected as a single coefficient. See [NIST on interval arithmetic](https://dlmf.nist.gov/3.1.ii). Write L(a,b) for the chosen signed lower bound. Suppose future readings of prefixes A_i have width at most w_i for i=2,…,m−1.

If L(1,m)>Σ w_i for one sign, the schedule of F66 with the exact-measurement budget always finds a witnessed interaction of a prefix with its next edit. In a batch partition [a,b] into intervals at measured interior boundaries. The sum of their signed lower endpoints equals the parent lower endpoint minus each new interior width once. This follows by cancellation of the two occurrences of each shared boundary with opposite signs. Subtract the remaining width allowance inside each child. The sum of resulting margins is at least the original parent margin. Some child retains positive margin, even if maximizing over both signs. The last adjacent pair has no remaining allowance.

The schedule uses nearly equal groups of gaps at each wave. With r waves the worst-case exact budget is the least b for which the r balanced integers summing to b have product at least m−1 after adding one to each. The implementation removes unused waves beyond ceil(log₂(m−1)), and never queries an already measured mask. For the matching exact lower bound use F66 directly on additive edge measurements. A smaller observed discrepancy may still yield a witness. The code always checks actual endpoint arithmetic and otherwise returns no witness.

Sol interval_proof independently derived the margin rule and sharpness for fixed prefixes. With baseline and singletons zero, full D∈[0,Σ w_i], make every intermediate prefix interval start where the previous chosen progress ended. Begin at zero for prefix two, let each new start differ from the last by at most the last width, ending with D at the full set. Neighboring intervals overlap, so no individual increment is forced to be nonzero.

Even unrestricted teams cannot uniformly improve the constant-width threshold with only these interval facts. Take exact zero baseline and singleton values. Every proper nonsingleton of size s has interval [(s−2)W,(s−1)W] and the full set exact (m−2)W. For any two disjoint nonempty subsets the sum band meets the union band at its lower endpoint (both singletons also work). Thus every proposed interaction is zero in some completion. Different completions can be needed for different proposals. A strictly positive aggregate discrepancy can certify existence while making individual certification impossible. Reflect for negative discrepancies.

## Implementation and evidence

Private module research/foundations/receipts.py takes a batch evaluator on bit masks. It records measurements and actual batches and returns the two teams and their effect interval if successful. The optional single-wave method draws two disjoint teams as in F65. With exact observations and an interaction of maximum order k it succeeds with probability at least 2^(−k−1) per independent trial by multilinear nonvanishing. For interval readings only the validity of returned witnesses is unconditional on the interaction size. No assumptions on parser behavior or compatible edits are inferred from Vepo.

Seed 69, Python 3.13.12. Run python3.13 -B verify.py in the evidence directory. Across 300 generated jobs and 8997 additional readings, all 301 positive-slack ordered runs succeeded. Returned witnesses in 292 exact ordered, 245 interval ordered and 275 randomized runs. Every reported effect enclosed the latent interaction and excluded zero. Checked 248 schedule budgets against recurrence and 8828 disjoint pairs in the sharp example through eight changes. Reservation 125000 structural checks plus unused 55000 correction allocation. No timing or inference estimate.

Manifest acd27a16daaea54f38cb3238034dd8498e8519c13e01923bb61a36e79bbdce74. Parent 0237b6694d21a32b1fd5195252ce8ed37a042e402c3f1ef24d8966f6ec0bc3ff. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 892dc615b001f893e6a7992b84385bfce26c6db97f27aae7d5a096b9b06c90ef, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory. Guarded three files, explicit sync, verified ID, bytes and modes. Scoped configured check formatting only. Saved syntax, all 86 direct Python tests and the documentation example passed.

Next vary uncertainty by team identity. Does a minimum-cost binary decomposition give the exact guarantee when arbitrary subset measurements are available?
