# Tests with different resolutions on different chains

Suppose a hidden order interleaves three **known** chains on N actions. Every w successive positions meet every chain. A query is a vector of three prefix lengths. It passes exactly for a prefix of the order. Otherwise it reveals an earlier omitted action and a later included action at rank distance ≤w. We can also require odd distances if all words satisfy the promise. For integer 1≤h≤√N, a deterministic batch of O_w(N³/h⁴) queries leaves at most O_w(N h³) possible prefix sets across all compatible orders. Query them in another batch to recover every rank. With h of order N^(2/7) this gives O_w(N^(13/7)) probes. This is a restricted model and does not give a matching upper bound for F271.

The idea is to cover regions of possible informative tests at several aspect ratios, a [geometric hitting-set](https://doi.org/10.1007/BF02187876) argument. The actual informative regions follow from the locality of a reported failure in **both** the true and proposed alternative orders.

## A large gap must be visible

Fix the true order. For a surviving prefix vector p, let t_i be the true position of the last included element in chain i, zero if none. Equivalently p_i is the count in that chain after t_i true actions. Sort these three times. Write a≤b for the ordered sizes of the two successive gaps. All constants below may depend on w.

Take grids in which two coordinates have step h² and the other has step one, including all choices of the fine coordinate. This costs O(N³/h⁴). Sol box272 supplied the key exclusion. Split chains at the largest gap into earlier and later groups. If b is much larger than w h², choose a time in the first third of that gap for the earlier group and one in its last third for the later group. For each group take the chain counts of the corresponding true prefix. These can hit the grid, because one chain per group can attain a multiple of h² inside the interval, and the extra coordinate is unrestricted.

The proposed vector fails since the earlier group omits some element before an included action of the later group. A reported violation must cross in that direction, as both projections are true prefixes. Every such violation also contradicts p, which takes still fewer earlier-group actions and still more later-group actions. Thus b=O_w(h²). For two known chains the same proof with step g in both coordinates gives O_w(Ng) surviving prefixes after O(N²/g²) checks.

## Locality rules out a large second gap

For a chain i let D_i be the distance to its nearest other cutoff time. When the gaps are large enough, one can independently replace each t_i by a time within D_i/(16w²), taking the true chain count there. Every such test rules out p. To see this, the modified times remain separated and define a nonprefix. Let x in chain i and y in chain j be the earlier missing and later included actions named at failure. Necessarily t_i<t_j. Let g=t_j−t_i and δ=g/(16w²).

If x is missing and y included also at p, the contradiction is immediate. If x is included at p, its true position is within δ below t_i. Then y lies at least g−w below t_j and is also included. In the proposed alternative order at cut p, x is at most w(δ+1) places back from the cut by the frequency condition. Yet y is at least floor((g−w)/w) places back because of its own chain. For g≥100w² this contradicts x preceding y. If y is excluded at p the reflected reasoning applies. It is within δ above t_j, while x lies more than g−w beyond t_i. In the alternative x is too far after the cut to precede y. This proves the exclusion.

Use all powers of two r≤h. Query each orientation of grids of steps

    rh, rh, max(1,floor(h²/r^(3/2))).

The first two are for the closest pair of chains. Their cost per grid is O(N³/(h⁴√r)), summable geometrically. For the closest two, D_i=a, while the third has D_i=b. For a sufficiently large C_w, if a≥C_w rh and b≥C_w h²/r^(3/2), the preceding exclusion hits a tested point. This uses the frequency condition, which permits each count to reach a grid value within its allowed time interval, taking a one-sided interval near the ends.

Count surviving vectors by the first cutoff time, chain ordering and both gaps. When a<C_w h, the largest-gap bound gives O_w(Nh³). Otherwise take the largest listed r with a≥C_w rh. We may enlarge C_w beyond twice the implicit largest-gap constant, so the end of the list does not bind. Then a<2C_w rh and b<C_w h²/r^(3/2). This contributes O_w(Nh³/√r), again summable. The times determine the count vector. No independent random success assumption is involved.

## Controls

Run python3.13 -B grid.py and parity.py in this directory. The first compares small true orders against all dense-chain interleavings with the same labels, explicitly intersecting reply sets on each proposed cut. At N=8 and two chains, steps one, two, three leave 9,13,17 possible prefixes including endpoints. For N=9 and three chains the h=2 test leaves 32. The second checks the promised N=12 parity-preserving case, where 50 probes leave 21 possible prefixes across six layouts. Counts here allow a separate common reply per competing layout, hence upper-bound any one fixed transcript. The first script also runs 10000 seeded numeric inequalities covering the two distance directions at larger gaps. Charges 28222+72278 structural units. Inference unknown. Saved ac8746131a26c02041c151141d32c2e860443c0d5569ce7a5db33cce5e788293, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 848510f57829c504a016f66e88385d85a26d35298fea44661c8b38b0422fc0b6.

Next test whether N h³ is sharp for the unresolved pool. A hidden alignment on two chains could mask movement on the third while allowing narrower movement of its own.
