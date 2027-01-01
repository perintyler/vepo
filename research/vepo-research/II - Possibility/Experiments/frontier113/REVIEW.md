Fresh Sol frontier113, one proof, unknown cost. Asked about common core overlap correction.

Yes, provided each cardinality has at least one unrestricted baseline maximizer outside the monochromatic-core region, or the best full-reward score inside that region is at least the unrestricted baseline maximum. Nonnegative large-term rewards guarantee the second condition whenever the first fails.

At a fixed cardinality, let D be the union of selections with C all zero or all one. Let A be the unrestricted baseline maximum with count a, B the full-reward maximum in D with count b, and R the baseline maximum in D with count r. Treat an empty feasible region as having score −∞ and count zero. Every large term vanishes outside D because it contains C. The count of selections outside D with score A is therefore t=a−r if R=A, and t=a otherwise. If B>A return B,b. If equal return A,b+t. If B<A and t>0 return A,t. Forced cases disjoint for nonempty C.

With signed large rewards, B<A and t=0 can occur, and the three summaries cannot resolve it. At cardinality one on {a,b,c}, take C={a,b}, so D={{c}}. Give {c} a baseline singleton reward of 5 and apply a reward of −10 when C is all zero. Baseline singleton rewards of (0,1) or (1,1) for a,b produce identical summaries (A,a)=(5,1), (B,b)=(−5,1), (R,r)=(5,1). The true maximum is 1 in both instances, with counts one and two respectively.
