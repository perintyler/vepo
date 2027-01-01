# The verification budget at fixed reliability

Saved 00b75af7cd6dc83498b1a1bf58e5bf67cbe6390648ebd51aedd1d76d65b03c09, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 7b2388f53e16f5cc799c6ccb65d929ff01c5eeccaf35bcec51394f2a0f3b9e86. In F452's critical window put μ=(ln n)/6. Both B=b(U) from F453 and J=ceil(log2 F) have total variation distance O(1/√μ) from a Poisson(μ) law. Thus log2 F and B have a standard normal limit after subtracting μ and dividing by √μ. This distributional scaling does not alone prove a variance asymptotic.

For any fixed 0<α<1 the least deterministic cap on extra site queries to recover the whole state with probability at least α over the model is

    μ + Φ^−1(α) √μ + O_(p,K,α)(1).

This applies to one extra parallel batch after the summaries and to adaptive questions. Even arbitrary extra binary questions cannot improve the first two terms. Computation and the initial reports are not charged.

## Coupling

Let X be the count of alternating simple cycles of lengths 3 through L=floor(n^(1/3)). By F452 its mean λ=μ+O(1), and the number of such cycles meeting any other short cycle has bounded expectation. Let I be the number of isolated short cycles. Then I≤J≤B by independent flips and cotree decoding. By F453, E B=μ+O(1). Thus for W equal to J or B we have E|W−X|=O(1).

For each candidate simple cycle γ let p_γ be the probability it occurs and alternates. Resample just its pairs and incidence marks conditioned on this event, keeping all other variables fixed. Call the new statistic W^γ. For length l the probability that W^γ differs from W+1 is bounded by

    p_γ + O(l/L + l² L/n).

To prove this, exclude the case of an already alternating cycle. Exclude any alternating excursion using non-γ edges between two of its vertices, possibly equal, with no condition on endpoint bits. Through length L the first moment bounds this by O(l² L/n). Beyond L its initial segment is a length-L trail from a cycle vertex costing O(l/L) by F452. In the absence of these events no alternating closed trail can meet the candidate vertices and use a non-γ edge, before or after resampling. A trail made solely of cycle edges can only be the full cycle. Hence the variable graph gains an isolated cycle, and the family of allowable flips doubles by independent reversal. Both statistics increase by exactly one. The p_γ term matters, as Sol fluctuations454 emphasized. Multiplying the bound by p_γ and summing gives O(1) since the length-l expected count is O(1/l) and max p_γ=O(n^−3).

## Approximation and fixed budgets

For a set indicator h use the Poisson [Stein–Chen equation](https://math.ucdavis.edu/~gravner/MAT235A/materials/df.pdf) λ f(k+1)−k f(k)=h(k)−E h(Poisson(λ)). Its solution has sup norm O(1/√λ). Indeed at k≥1 the numerator in the solution is the centered cumulative sum through k−1 and the denominator is λ times the Poisson mass at k−1. Bound the numerator by the smaller tail. Within √λ of the mean the mass is Ω(1/√λ) by Stirling. Farther out the appropriate tail-to-mass ratio is O(√λ) by geometric summation. Take f(0)=0.

In the expected equation replacing W f(W) by X f(W) costs O(1/√λ). The new expression is Σ p_γ E[f(W+1)−f(W^γ)] and has the same order by the coupling. Taking the supremum gives the total variation claim at λ. Replacing λ by μ costs O(1/√μ), by integrating the derivative of Poisson masses and using its summed absolute value ≤1/√λ locally.

With cap Q, success is at least Pr(B≤Q) by F453. Given an observation the uniform posterior gives success at most min(1,2^Q/F). Its expectation is ≤Pr(J≤Q)+Σ_(r≥1) 2^(1−r) Pr(J=Q+r). The sum is O(1/√μ) by total variation and maximum Poisson mass. Both success bounds therefore equal Φ((Q−μ)/√μ)+O(1/√μ), uniformly in Q, by the normal approximation for Poisson sums with bounded third moments after splitting into ceil(μ) independent equal-rate terms. Inverting at fixed α gives the cap.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Exact rational weights at n=4,c=2,p=1/2. Enumerated every conditional state class and smallest separating batch by brute force. In probability mass 15/16384 the cotree batch takes three reads where two suffice. The finite upper control uses the looser bound min(1,2^(Q+1−J)). These fixtures verify the decoder sandwich, without claiming convergence from four sites. 437898 charged units including replay. Inference unknown. Next test a working exact counter decoder and study structured deviations from the independent graph model.
