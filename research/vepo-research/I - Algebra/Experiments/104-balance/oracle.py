from balance import encode,decode,size,Site,Board
from footprints import Footprints
from itertools import product,combinations
from random import Random
from collections import Counter
from math import comb
C=Counter()
for n in range(9):
    for R in range(7):
        k=min(n,R)
        low=sum(comb(R,j)*comb(n,j)*2**j for j in range(k+1))
        assert low<=size(n,R)<=4**k*low
        if size(n,R)<30000:
            for v in range(size(n,R)):
                d=decode(n,R,v)
                assert encode(n,R,d)==v
                C.update(codes=1)
print(C,flush=True)
rng=Random(104)
for _ in range(400):
    R=rng.randint(1,4)
    n=rng.randint(2,7)
    mid=rng.randrange(1,n)
    ranks=[rng.randrange(R) for _ in range(n)]
    H=[(j,) for j in range(n)]+[(i,j) for i,j in combinations(range(n),2) if (i<mid)==(j<mid) and rng.randrange(2)]
    statuses=[rng.choice((True,False,None)) for _ in ranks]
    raw=[v if v!=None else rng.choice((True,False)) for v in statuses]
    starts=[0,mid,n]
    sites=[Site(ranks[a:b],[tuple(i-a for i in e) for e in H if a<=e[0]<b],statuses[a:b]) for a,b in zip(starts,starts[1:])]
    game=Footprints(ranks,H,2)
    board=Board(R,[(s.n,s.snapshot(R)) for s in sites])
    def compare():
        s=sites[0]._status+sites[1]._status
        f=[i for i,v in enumerate(s) if v is False]
        u=[i for i,v in enumerate(s) if v is None]
        cost=len(game.repair(f,u))
        assert board.needed()==cost
        C.update(decisions=1)
    for j in range(21):
        if j:
            e=rng.choice(H)
            k=int(e[0]>=mid)
            for i in e:raw[i]=rng.choice((True,False))
            board.receive(k,sites[k].reset(R,[i-starts[k] for i in e]))
            assert board.needed()<=2
        compare()
        while (k:=board.dispatch()) is not None:
            board.receive(k,sites[k].query(R,lambda i:raw[i+starts[k]]))
            compare()
        assert board.answer()==min((r for i,r in enumerate(ranks) if not raw[i]),default=None)
        C.update(answers=1)
    C.update(board.work)
print(C)
