from tie589 import *
r=Random(589)
total=0
for t in range(100):
    B={i:0 for i in range(6)}
    A={frozenset(r.sample(range(6),r.randint(1,4))):r.randint(1,10) for i in range(9)}
    W={i:r.randint(1,9) for i in B}
    s=Rewards(B,A)
    q=curve(s,W)
    for v in [x for x,line in q if x]+[Fraction(1,3),Fraction(1)]:
        scores=defaultdict(list)
        for j in range(64):
            S=set(bits(j))
            scores[v.numerator*sum(W[i] for i in S)-v.denominator*sum(c for g,c in A.items() if g&S)].append(S)
        T=scores[max(scores)]
        assert opt(s,W,v)==(len(T),set.intersection(*T),set.union(*T))
        assert s.flow({i:w*v.numerator for i,w in W.items()},v.denominator)[0]==max(scores)
        total+=64
print('exhaustive',total)
