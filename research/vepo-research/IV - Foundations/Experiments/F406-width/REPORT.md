# A phase change in two-wave allocation

Saved 66b4bcda957573143e99c7c797dc681fef42260ab61777100a2c73c9a967da24, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 683ab6af4e70826139d62de6e7c39c16fe9f20388df1a78ffa8cc33d69e3bde7. F402 capacities, terminal one, ignoring the separate geometric truncation. Let L→∞ be the common integer label budget, n=log₂ L. Give two rounds a total of (z+o(1))n workers for fixed z>0. The optimal number of distinguishable hypotheses divided by nL tends to

    max(z/2, z−1/2).

For z>1 the optimal second round uses (1/2+o(1))n workers. For z<1 it uses o(n), yet zero workers in that round is asymptotically inadequate. In addition, when first and second widths are proportional to n with distinct fixed positive coefficients, putting the larger first always wins eventually. This extends F404 beyond fixed widths. The finite comparisons in F405 remain valid. See the [bounded separating systems context](https://www.sciencedirect.com/science/article/pii/S0166218X19304974).

## Capacity at a fixed allocation

Use natural logs for this derivation. Let a∼α log L be the first width and b∼β log L the second. Define

    D(x)=(1+x)log(1+x)−x log x,    c(x)=x/D(x),    F(x)=min(1,(1+x)/2).

The second-round capacity C divided by L tends to x=c⁻¹(β). Indeed the final full degree t in F402 has t/b→s solving D(s)=1/β, by the factorial asymptotic log(m!)=m log m−m+O(log(m+1)) applied at fixed test ratios on either side of s. The ratio of full count to per-coordinate cost through degree t is (b+1)/t. The partial layer has corresponding ratio b/(t+1) up to a rounding loss below one word. Both ratios tend to 1/s=x, using D(1/x)=D(x)/x. The function c increases from zero to infinity since c'=log(1+x)/D².

In the first round if C≥L, capacity is C+aL. For L/(a+2)≤C≤L buy all words through degree one then spend the remainder on degree two, giving C(1+a)+floor(a(L−C)/2). Thus total capacity divided by L log L tends to α F(x). This also gives the upper bound α/2 if b=o(log L), since monotonicity in b yields C/L→0 and degree two or higher costs at least two. If a=o(log L) and b=O(log L), the bound C+aL suffices.

## Order and optimum

For x<1 the derivative of c/F has the sign of log(1+x)−x² log(1+1/x). This equals x times the integral on [0,1] of 1/(1+xt)−x/(x+t), positive by direct comparison. For x≥1, c/F=c. Hence for any fixed α>β>0, α F(c⁻¹(β)) exceeds the swapped expression.

Set T=α+β. For 0<x<1 put Q=(1+x)/D. Then Q'=log(x)/D²<0. Consequently

    (T−c(x))F(x) = T/2 + x(T−Q(x))/2
                  < (1−x)T/2 + x(T−c(1)).

For x≥1 the objective decreases. The two candidate limits are T/2 and T−1/(2 log 2), with the latter feasible whenever it is larger. Sol width406 supplied these calculus checks. Taking subsequences of width fractions establishes the upper bound even for schedules without a limit. Conversion to base two yields the claim.

For the zero-fraction endpoint let b=ceil(3 log L/log log L). Then C/L→0 but t≤ceil(b√(log L)) for large L because the binomial cost there is at least (ceil(b√(log L))/(b+1))^(b+1)>L. The two adjacent count-to-cost ratios above give C/L≥(1−o(1))/√(log L), enough for the degree-two first round. Thus this schedule attains the endpoint. Simply using one round gives O(L), losing a diverging factor.

## Checks

Python3.13.12 -B offline.py reproduces first.txt. Exact integer counts at powers of two through exponent 1024, with floating log choices of widths and rounded displays. All sixteen fixed-ratio order comparisons favored wider first. The grid of second widths in sixteenths illustrates the upper branch and misses the vanishing-share optimum in the lower branch. At z=0.75 and n=1024 the grid gives 0.31590 versus asymptotic 0.375. 14332 guarded binomial calls with replay. Inference unknown. Next resolve the missing second scale and the finite shift of the threshold.
