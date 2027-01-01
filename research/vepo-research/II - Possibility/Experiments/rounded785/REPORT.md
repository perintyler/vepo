# Recovering the exact price response in a bounded slope interval

Private 5123e855cebe7a7e6ef1620980d2f3d2cb416c7768f5a1cc6bb36c396330103d. between784 aa830ef64bd7f5b7b318ea1e892011d5a50fec068acfdc6006a875881a5ee27d. Direct runs archived, bash "$E/replay.sh" in Slot. Same fixtures and distance modes 426 and 409, price measured in mean disagreement per labelled byte. The slopes are an exploratory band selected after prior work. No extrapolation to other workloads.

Use the between784 central intersection bound. Floor every central literal charge and the root allowance after dividing by a common power of two so sums fit 61 bits. Since sum of floors never exceeds floor of sum, the reverse allowance pass preserves every potentially exposed derivation. Use packed scalar arrays with an unreachable sentinel. Evaluate exact hulls over surviving arcs and trim locally to extremes exposed on open subintervals. Any root extreme wins on such an interval. Choose a generic price there, avoiding all isolated child intersections. Its children must win locally, since any improving substitution would improve the root. Sol also supplied the exposed-face proof in REVIEW.md. All objective comparisons use the original integers. Deliberately four-bit floor filtering passed 849 classes on 401 tiny grids at three bands.

In (0.0001,0.0003), the two broad bands previously exhausting the periodic high-water control now finish. Double gives 25 vertices, 57712 to 98008 bytes including all four narrow references. Greedy gives 20 vertices from 53867 through 78363. First and last interior vertices on each curve verified by exact scalar solves at neighbor chord prices. The 65536 bracket on double matches. Counts omit verification probes.

| mode | degree split trials | candidate slots | retained vertices | sort allowance | single-point dichotomic trials implied |
|---|---:|---:|---:|---:|---:|
| double | 6223480 | 975836 | 414636 | 5065819 | 93145668 |
| greedy | 26779283 | 508066 | 236311 | 2491559 | 344080347 |

This combines [parametric AND/OR envelopes](https://terpconnect.umd.edu/~raghavan/preprints/bicriteria.pdf) and a safe integer relaxation. The final column is exact accounting for a specified [dichotomic search](https://coral.ise.lehigh.edu/~ted/files/papers/BICRIT2.pdf) using the same full endpoint oracle from scratch at each price with single extreme tie breaking. With v vertices it performs two endpoint queries, v−2 discoveries and v−1 adjacency checks. Each probe scans the identical requested degree splits independent of weights. The implied counts follow without executing those full baselines. Both need compilation and voting. Incremental solvers can avoid scans. No runtime claim. Prior unconstrained envelopes exhausted guards. Unsupported vectors and edge ties remain invisible.

Both fixtures have a largest adjacent gap of 7112 bytes, with different loss differences. Next identify whether it is the same discrete change and test automatic refinement for budgets in the gaps.

Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195

```

Evidence e42cc073a9b9135e3655bbe5b7191c47762781a8dfc49043c1214becab388c1d.
