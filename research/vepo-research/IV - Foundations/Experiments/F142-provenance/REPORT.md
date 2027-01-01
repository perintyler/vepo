# A finite Vepo probe planner with explicit shared-input hypotheses

Each trial binds one full saved revision ID and path. A fault flag is a stable binary function of declared independent source variables. The common lower bound p on the marginal probability of a fault must be justified conditional on whatever information was used to set the design. No source model or forecast is learned from bytes or IDs here. With budget B the goal is one actual fault. Missing every flag does not certify the software.

## Finite certificate

provenance.py uses integer tickets a_i with sum T. The largest total at any named source is d. With private draws let J=Σ a_i X_i for flags X_i. The chance of missing conditional on the flags is ((T−J)/T)^B, as the B selections are independent uniform ticket draws with replacement. Cache duplicate targets. For 0<r≤1 upper bound the miss by

    max_{0≤j≤T} ((T−j)/T)^B r^(−j) · (1−p+p r^d)^(T/d).

Indeed the maximum bounds the conditional miss divided by r^J, and the fractional Hölder inequality applied with weights a_i/d bounds E r^J by the last factor. See [Wang et al.](https://proceedings.mlr.press/v76/wang17a/wang17a.pdf). Every candidate r gives a valid certificate. The log objective as a function of ln r is convex, a maximum of affine terms plus a scaled log-sum-exp. Binary search uses the right derivative, choosing the smallest maximizing j. Test neighboring points on a grid of step 1/256. Raise the whole bound to d and use exact integer comparisons to round its dth root up to a multiple of 2^−48 or cap it at one.

A single selection gives the alternative upper bound 1−p. For B=2 use F140's exact variance envelope as well. For deterministic tickets inspect every positive-ticket trial within budget. Fractional Hölder for the no-flag indicators gives (1−p)^(T/d). Unlike a naive binomial rule these proofs require no extrapolation from exponential moments to higher integer moments, which F141 refutes.

## Search and proof limits

The planner increases the prices of inputs used by selected trials. Starting at unit prices, give the next ticket to a trial of least total incident price, and multiply all prices it touches by 5/4. If there are m named sources and optimal fractional matching value M, then the largest load after T steps satisfies

    (5/4)^d ≤ m (1+1/(4M))^T.

Indeed the weighted average of incident price totals under the normalized optimal matching is at most total price divided by M. The chosen minimum costs no more. Compare the resulting price sum to the largest price. This does not imply optimality at a fixed short horizon. The implementation searches 128 prefixes, compares the largest T/d among all prefixes and among those fitting deterministic support, divides out common factors and certifies the two alternatives. A different allocation can be supplied directly to certify.

Sol sample_proof independently verified the bound and gave the strict three-trial example. Put one trial on each pair among three independent sources, with p=1/2 and B=2. A deterministic list on its all-clean transcript can be made redundant by using the common input of the two chosen trials. Hence the best deterministic worst miss is 1/2. With one ticket per trial, r=1/2 the geometric bound is (5/8)^(3/2)<1/2. The implemented variance option gives 5/12. In the all-shared and disjoint controls at B=2 the planner selects fixed probes with bounds 1/2 and 1/4 respectively.

## Evidence

Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 43bdf413c975c74ad9d6160768ba48ca28e9fca96d3e14e955688998abf05482, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory. Parent afd57346585a7f7d438cf0dea77081a11b0d1fe78a60a3707ff804627da271ed. Three new paths guarded under that parent, explicit sync lifted zero, saved bytes and executable modes confirmed. Python 3.13.12, python3.13 -B -m unittest discover -s research/foundations -v passed 144 tests including seven new ones. The four-trial test enumerates all 81 choices of an incident shared bit to copy per vertex of a complete graph, and all 64 input assignments. Checked the example, 70 saved syntax paths, and vepo check restricted to the three new paths. The configured check ran cargo fmt only and no Rust tests.

With the Slot research/foundations in PYTHONPATH run probe.py and native.py in the evidence folder. The native replay used three saved revisions with controlled ranks (0,2) and (1,1), producing three named clean receipts and no witness. The repeated draw required one read. These ranks and source labels are fixtures. They provide no statistical validation on the real revisions. Invalid receipts, selection bounds and first-fault stopping were tested locally. Structural bill 1096000 including replay reserve under four million. Three native calls, inference costs unknown. Manifest 07e431c180784c26a8b4f3737448cf60ea774c4b933437f8b4d586fe2124a048.

How can we make the dependency declarations themselves verifiable? A file list may hide how much control an input has over the result. Can a semantic representation certify reusable independence without rerunning each candidate?

