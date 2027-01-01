# One extra evaluation saves logarithmically many verification bits

Take t independent paths x_i, a_i=F_i(x_i), b_i=G_i(a_i), all bits. Each root and each function entry is an independent arbitrary unknown. A worker knowing the instance sends a message. The verifier uses two waves and at most 3t+B single-entry evaluations to recover all actual states or reject. All instances have a successful message. No message can induce a wrong result.

For B=0 the fixed-length price is t bits by F173. For B=1 the exact price for every t≥1 is

    t + 1 − floor(log₂(t+3)) bits.

An incorrect early guess can be detected before final dispatch. Its position conveys information required to complete two paths. No error in the result is allowed.

## Capacity of a single message

Let 0≤B≤t and define

    V(l) = Σ_{j=0}^{min(l,B)} binom(l,j) · 2^{min(t−l,B−2j)}
    p = 2^{−t} max_{0≤l≤t} V(l).

The maximum fraction of all equally weighted tables that any one message can accept is exactly p. To show necessity, every actual entry must be probed by soundness under a one-entry change. Treat the root values as available after wave one because their probes are mandatory. For terminal entries only the coverage matters. Conditioning on independent terminal tables provides no information about any root or middle answer. Their early probes can be counted toward the eventual queried sets even when the verifier uses the resulting bits.

Say l middle functions have exactly one early probe. Let j of those miss their actual address. This has probability binom(l,j)2^{−l}. If none of the other t−l have early probes then j extra probes are already spent and t−l+j middle results are still independent uniform bits given the first transcript and roots. One additional probe allows both terminal entries on one of those paths to be covered instead of guessing its input. Thus at least max(0,t−l+2j−B) independent guesses must succeed, and j>B cannot be afforded. If d of the other middle functions were fully queried early, the excess already spent rises by d while the unknown count drops by d. The same lower bound on guesses still holds. The final batch is fixed before any further answers. Multiplying probabilities yields the formula.

For attainability use one early probe on each of l paths, none elsewhere. After counting misses, fetch the missing middle values and every known terminal input. Spend remaining slack covering both terminal possibilities where needed and guess the other inputs, checking after all replies. Reject if any needed entry was absent. This attains the fraction stated. Moreover uniform random early and late guesses give each fixed input that same probability p. By taking independent candidate policies, a union bound over the 2^{5t} possible tables gives a cover. Hence the least message count M satisfies

    1/p ≤ M ≤ ceil((5t ln 2 + 1)/p).

The sampling proves existence of a deterministic family. The verifier receives only the member index.

## Exact construction with one extra probe

For B=1, V(t)=1+t/2 and V(l)=2+l/2 for l<t. The optimum at t−1 gives M≥2^{t+1}/(t+3). First take t=2^r−3 for r≥2. Reserve the last path. Write n=t−1=4(2^{r−2}−1). Assign four coordinates to each nonzero (r−2)-bit column, with four distinct two-bit tags within that group. The message specifies a binary center c of length n whose selected columns sum modulo two to zero. The independent coordinate constraints number r−2 because every unit column occurs, so this takes n−(r−2) bits. The empty center is valid when t=1.

For the first n roots x let z be the sum of their selected columns. If z=0 send c=x. Otherwise choose the unique coordinate j with column z and tag

    (a_t, parity of a₁,…,a_n).

Flip x_j and send the resulting center. In wave one request every root and the first n middle entries at the center guesses. The verifier can now locate the mismatch. Reject more than one mismatch.

* With no mismatch, request the last middle entry, both last terminal possibilities and each other terminal's known input.
* With one mismatch j, its tag predicts a_t and the parity. The other n−1 middle states are already known, so parity determines a_j. Request both still missing middle values and one terminal entry per path using the predictions. Reject any disagreement.

Each case costs 2t−1 then t+2 evaluations. A true message always works and acceptance certifies the entire trace. There are exactly 2^{t+1}/(t+3) centers, attaining the lower bound. For general t use the largest such block that fits. Send each extra root bit directly, and verify those paths in three probes apiece. This attains the rounded fixed-length lower bound. Sol one_probe found an independent related construction with two candidate corrections at t=2^r−2. Both use the syndrome method behind [Hamming codes](https://bioinfo.uib.es/~joemiro/comptrans/HammingIntro.pdf). Here the worker deliberately selects a mismatch location and its predictions are checked by table queries.

## Proportional slack

Let B/t→β∈[0,1], H the binary entropy function. The asymptotic bits per path are 1−g(β), where

    g(β) = H(β)−β           for 0≤β≤1/5
           log₂(5/4)+β      for 1/5≤β≤2/5
           H(β/2)           for 2/5≤β≤1.

It suffices to evaluate V(t) at exponential scale. For a term j in V(l), put h=min(t−l,B−2j). If h≤0 its value is bounded by the corresponding term of V(t). Otherwise choose floor(h/2) additional positions among h of the unused t−l positions. This gives a term of V(t) at index j+floor(h/2) with zero exponent penalty, of size at least the original term divided by h+1. Thus max V(l)≤(t+1)²V(t). The usual binomial bounds give the maximum of H(x)+min(0,β−2x) over 0≤x≤β. Its maximizing x equals β, 1/5 or β/2 on the indicated intervals. The finite covering factor adds only logarithmically many bits.

## Evidence

Run python3.13 -B check.py. Checked volume inequalities for all t≤30, and for t=1,5 enumerated all relevant true roots excluding the reserved one, middle bits and centers. Each instance has exactly one accepting center. In the five-path fixture each of eight centers covers 64 of 512 projected instances. The test also reports selected t=200 lower bounds. Charge 209502 structural units. Inference costs unknown. Saved 7f9aaf7aa856df152396b632665f0168e6460c5502efb3f738a980afb74d8737, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edits. EVIDENCE.sha256 digest 48c9b4bf093a74b42b9d7f6446abbdc56bbb64af57ea5eb9315ce0b1e0641fe3.

Next implement the exact one-extra code and independent replay on state-selected saved software checks.
