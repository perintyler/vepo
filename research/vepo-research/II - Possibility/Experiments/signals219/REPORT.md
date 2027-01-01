# How many hit tests select the right base?

For the fixed surviving overlay218 menu, a feature is a distinct nonempty rejection set of a positive-price path at which candidates differ and the two rejection masks differ. It reports whether the batch intersects that set. Choose a static subset of features and return one optimum base from the resulting bit pattern. The overlay itself still requires lookup. Same private bc7436e771d256d67015a51da45b879bfe2c590201d5925041f8279b4ca0e2fd, nine historical triples in toll213/data.log. Candidate masks and data from overlay218 and curve215. No execution or timing claims.

|Triple|Features|Minimum needed|Reachable cells for chosen tests|
|---|---:|---:|---:|
|604|53|18–53|open|
|513|37|6–37|open|
|144|4|2|4|
|168|6|3|5|
|192|8|4|16|
|240|2|1|2|

The other three have a single base, hence no tests. Four nontrivial cases halve the number exactly. This compares to testing all differentiating masks once each. It says nothing about arbitrary tests, adaptive question order or the rest of the request work.

## A proof by totals

Start from singleton and pair signatures, the extremes and 5000 seeded random unions on large inputs. Use all reachable feature sets when width ≤14. In a cell intersect the sets of winners. An empty intersection gives a subset of batches that must be split, so require at least one feature varying among them. Solve the resulting minimum hitting set by branching on the smallest unhit row and repeat. This extends [test cover](https://users.dimi.uniud.it/~giuseppe.lancia/psdir/TestCover.pdf) to groups of indistinguishable inputs with no common acceptable answer. Every such constraint is necessary. Sol's three-way tie example has pairwise agreement but common cost 12 versus 11 individually. The smallest feasible sample support is a lower bound.

Certify a proposed support up to twelve tests using integer arithmetic. For any subset of these tests required to be zero, their union Z must be avoided. The number of compatible batches paying a term for hit set A is 2^(n−|Z|) minus 2^(n−|Z∪A|). Sum per base and invert the subset sums to exact cells. Add the cheapest aggregate in each. This equals the known curve215 adaptive total iff some choice in each cell attains every individual optimum, since all gaps are nonnegative. Cost exponential in tested features, independent of represented batch count beyond bit widths. One pass uses the prior independent oracle.

At 513 the five-feature sample winner fails by 8413598165648197079373522009629420158976 total bytes over 2^480 batches. Extremely small mean error is still a failure. All six size-five transversals of the learned necessary constraints failed, implying a minimum of at least six. At 604 the sample alone forces eighteen and the inversion was beyond the cap. Controls included 3094 tiny batches, exhaustive smaller-test rejection and exact cell cost recomputation. From Slot set E here and use bash "$E/replay.sh". Passed including evidence 2b0023e83fe4d9a1fd2dfaa29462c75e412fd3fbd53b47384239b34ec0f9550a. Next separate rare errors by optimizing signed hit costs within a constrained cell.
