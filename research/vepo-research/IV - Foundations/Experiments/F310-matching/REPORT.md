# Exact full-history rate for read-once AND/OR verification

Saved 6339210f3831f003e4fd45d176680a014b99f4c9b89aca1a7d691f149ea69025, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 20412d03a51348decc71d3e776d492fac75c7358789f0df0beb809e9ecb4cb75.

Let a known read-once monotone AND/OR formula act on n≥2 independent, full-support Bernoulli checks. Observe h iid histories of all n outcomes before choosing b simultaneous observations. The objective is probability of exact certification under all completions of the next run. Require additive regret ≤ε with confidence .9. For 0<ε≤1/512 the minimax history count is, up to universal factors,

    b log(n/b) / ε²                       when 1≤b≤n/2,
    k log(2 min(k,n/k)) / ε²              when k=n−b≤n/2 and k≥1.

The two expressions agree to constants at equality. F304 proves the first regime and a lower bound Ω(k/ε²) in the second. Taking the smaller of F304's finite family bound and F307's tree bound proves the second upper bound. Here we close its remaining logarithmic gap. Compare [PAC subset selection](https://www.cs.utexas.edu/~ai-lab/pub-view.php?PubID=127167). Every full row here samples every coordinate and regret concerns Boolean certification. The reduction must account for information in a whole row and for all unintended choices.

## A matching of rare pairs

Suppose k≥2 and n≥4k+1, the only cases still needed. Let m=min(k²,floor((n−1)/2)). Use m disjoint pairs. Each full pair of active endpoints suffices to satisfy an OR. There is also a single fair bit that suffices. Conjoin any n−2m−1 extra bits as mandatory with total failure probability ≤1/32. Take p=1/(4k), δ=256ε≤1/2 and q=p(1−δ). All endpoints have probability p except the left endpoints of a uniform hidden k-subset of pairs, which have probability q. Omit exactly their right partners.

First consider only the matching with k omissions. Write a_i for left probabilities and call a pair touched if either vertex is omitted. Ambiguity probability is

    ∏untouched (1−a_i p) · [1−∏touched (1−w_i)]

where w_i is the observed endpoint's activation probability for single omissions and one for double omissions. The two factors refer to disjoint inputs. The first rules out certification of true. The bracket requires some touched pair to be capable of success. Any double omission thus costs ≥15/16 since m p²≤1/16. Intended risk is ≤kp=1/4. Otherwise correcting one error switches an omitted hidden left to its right partner or moves an ordinary omission to an untouched hidden right. Such an ordinary omission exists whenever a hidden pair is untouched. Each correction weakly decreases the first factor, bounded below by 15/16, and reduces the bracket by at least (p−q)(1−kp). Thus the regret per missed right is at least 45δ/(256k), including the double case. Sol pair310 supplied the exchange proof and constants.

Observing the fair and mandatory bits multiplies risk by at least 31/64 and at most 1/2. If any mandatory bit is skipped then true cannot be certified, giving risk at least the probability of true, ≥31/64. If just the fair bit among these extra bits is skipped, on mandatory success with no active pair the answer is unresolved, probability ≥(31/32)(15/16). Intended risk ≤1/8. Hence over all batches regret is at least tδ/(13k) for t missed right partners. ε-regret implies t≤k/16. Decode the omitted right indices, arbitrarily completing to size k.

The KL per full row against the all-p reference is ≤k(p−q)²/(p(1−p))≤δ²/3. Under that reference approximate recovery of the uniform hidden set has probability ≤exp(−.59k log(m/k)) by F304. Binary data processing gives Ω(k log(m/k)/ε²) histories. As m≥2k and m=Θ(min(k²,n)), this proves the claim. For k=1 or n≤4k the earlier lower bound already suffices. With no extra inputs, the same lower bound holds directly on a matching of 2m vertices, in particular for m=k². Thus degree one can carry the logarithmic factor when the number of omissions grows.

## Checks

From this folder run python3.13 -B offline.py and python3.13 -B control.py, comparing first.txt and second.txt. All omission sets and assignments at k=2,m=4 for six secrets on the plain and padded matching, plus zero tilt on the padded case. Minimum k·gap/t exceeded .053 with positive tilt, fell to zero at no tilt. Analytic numerical checks through k=129. Without the fair alternative, the initial negative control at mandatory probability 31/32 still favored intended omissions. The additional exact comparison at 65535/65536 reversed the ranking. Omitting that mandatory bit and 63 intended bits beats choosing all 64 intended ones. See PADDING.md and CONTROL.md. First pass 686384 structural units, reserve one further replay under 1600000. Inference unknown. Next ask whether degree or neighborhood dimension controls the remaining price of input reuse across many terms.
