# A bound independent of the number of checkpoints

Let h specified actions form a chain and let m other actions be free. Each prohibited prefix pattern involves at most three actions, including at most two free actions. Endpoints are valid. Then the number of connected components under adjacent legal swaps is at most C^m for a universal constant C, **regardless of h**. The exponential scale is necessary already at h=1 by F239. For h=0 only ordinary precedence remains. This strengthens the gap enumeration bound (h+1)^m. It leaves general ternary rules without a fixed chain open.

## Proof

Use the F245 formula with bits X_{i,k} for action i before checkpoint k. Keep the clauses in their natural form. A rule involving at most one free action gives only a bound or contradiction, since at a fixed gap a forbidden presence forbids all earlier placements too and a forbidden absence forbids all later ones. Use unit clauses for such bounds. Binary prerequisites between free actions give horizontal implications at all levels. For each unordered pair of free actions keep at most six ternary rules after the following simplification.

1. If x cannot be first among x,y,t_j, only the largest j matters. In the implication graph this gives a positive horizontal edge from x to y at all levels k≤j. If x cannot be last, only the smallest j matters and the edge is y to x at k≥j. Allow both choices of x.
2. If the checkpoint cannot be first, only the earliest such checkpoint matters. Dually for last keep the latest. Each gives two sign-changing implications at the single indicated level.

Contrapositives are always included. Adjacent levels have forward implications by monotonicity. A reverse implication arises when an action is forbidden from an interior gap by a directed cycle. At gap g a within-gap edge from a given rule is present precisely when its horizontal implication is active at both levels g and g+1, with direction reversed between the precedence graph and positive implication graph. At the outer gaps the corresponding cycle exclusions become units.

Assume satisfiability. Contract the strongly connected classes of the implication graph. Ignore forced classes and classes with one literal. The truth values on the remaining classes identify the component by the single-bit connectivity criterion of F239. Indeed a nontrivial class cannot change by single-bit flips, and assignments agreeing there are linked by flipping differing literals in implication order, sinks first. Forced classes cause no variation.

### A sparse set of witnesses

Mark the two implications at the endpoint level of each retained ternary rule, including the contrapositive. Every remaining class contains a marked edge.

A class involving both signs must have a sign-changing edge, and cannot contain an internal unit implication as that would force a value or contradict feasibility. For a purely positive class, if all its edges are horizontal, there is a horizontal directed cycle. Otherwise it must contain a descending edge to return from a higher level. That edge came from a horizontal cycle through the same action active by the same rules at both levels, so the class again contains a horizontal cycle. Pure negative classes follow by complementation.

Take one such horizontal cycle, fixing a generating rule for each edge. Their common activation interval is contiguous. Across each pair of consecutive levels in that interval the corresponding within-gap cycle creates reverse implications, so every copy of the cycle lies in the class. An endpoint set by a nonconstant rule supplies a mark. If every edge comes from constant precedence the cycle is impossible in a feasible order. This proves the assertion including intervals of length one. Sol mix246 independently confirmed the interval argument.

### Transfer from stable matching theory

Order the remaining classes by implication reachability. Their false sets are downsets. Each signed action contributes a chain of classes, since its level bits are monotone. Any subfamily of s classes touches q underlying actions satisfying

    s ≤ 12 binom(q,2) ≤ 6q².

Indeed choose an internal mark for each class. Marks cannot be reused, and both actions supporting a mark occur in that class. Cover by the two signed chains for each action, taking five indexed copies of each. Now at least 5q≥2√s chains meet every subfamily. This is a 10m-mixing poset in the sense of [Karlin, Oveis Gharan and Weber, Definition 2.4 and Theorem 2.5](https://arxiv.org/pdf/1711.01032). Their theorem gives at most c^(10m) downsets. The chain family is indexed and allowed overlap. The imported bound concerns arbitrary mixing posets. The transfer here is the reduction to such a poset by charging threshold implications.

A second bound is (h+1)^(m/2). Select one representative of each complementary pair of classes, and use the vector of class values under a uniformly sampled component. Each coordinate occurs on at least two underlying actions by the mark argument. On one action the vector of all incident class values has at most h+1 patterns because it is determined by that action's gap (complement a literal when necessary). Summing the entropies of the projected vectors counts the full entropy at least twice by the chain rule and reduction of entropy by conditioning. Thus twice the log component count is at most m log(h+1).

## Why arity matters

With four allowed actions but still at most two free ones per rule, use disjoint free pairs. For each j=1..h/2 at even h, while checkpoint 2j−1 is present but 2j absent require both members of each pair to have identical membership. Each direction is one prohibited four-action pattern. No pair member can be executed in these gaps. The two actions of a pair must lie in the same even gap, which they can choose independently of the other pairs. Their gap cannot change by an adjacent swap. With no other constraints the fiber is connected, including any spare free action which has no restrictions. This gives (h/2+1)^floor(m/2) components. The threshold charging argument fails for rules gated on bounded intervals. The same pair can recur arbitrarily many times.

## Checks

Python 3.13 -B mixing.py, seed 246. Of 2455 random systems on 2–8 free actions and 3–24 checkpoints, 1384 were feasible and 130 had a variable nontrivial class. Every such class had a mark. For the three smaller sizes the feasible formulas were also checked for actual single-step components, signature counts and the entropy bound by enumerating gap assignments. Four-action examples matched 2,4,9,8 components. Total 275690 structural cases. Inference unknown. Saved 9b6c3baac2e460a02d13bd9c3533d00c343451a3186ad8fd18f4517f55c51414, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 3c9d8074bf25714ace5a6f03bbab2c43f7e0b6b6d5b7b80a5b274b0c96965f2b.

Next remove the arity bound while retaining at most two free actions per rule. Seek a sharp bound via alternating orders in consecutive gaps.

