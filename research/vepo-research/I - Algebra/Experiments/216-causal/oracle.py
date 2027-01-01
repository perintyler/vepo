from causal import Causal
from collections import Counter
from itertools import combinations,combinations_with_replacement,permutations,product
cases=trials=prices=stale=0
for n in range(1,5):
    arcs=list(combinations(range(n),2))
    for mask in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for t,(i,j) in enumerate(arcs):
            if mask>>t&1:d[j]|=d[i]
        def legal(seq):
            x=0
            for i in seq:
                x|=1<<i
                if d[i]&~x:return False
            return True
        paths=[s for s in permutations(range(n)) if legal(s)]
        for teams in product(range(n),repeat=n):
            if tuple(dict.fromkeys(teams))!=tuple(range(max(teams)+1)):continue
            def proj(seq,a):
                return tuple(i for i in seq if teams[i]==a)
            histories={s[:i] for s in paths for i in range(n+1)}
            for ts in (combinations_with_replacement(paths,2) if n<=3 else [(paths[0],paths[-1])]):
                z=Causal(d,teams,ts)
                cases+=1
                price=0
                for r in z.masks:
                    others=[a for a in z.masks if a!=r]
                    obs=[]
                    for hist in histories:
                        own=proj(hist,r)
                        words=[proj(hist,a) for a in others]
                        x=sum(1<<i for i in hist)
                        for j in range(n):
                            if teams[j]!=r or x>>j&1:continue
                            ok=not d[j]&~(x|1<<j)
                            obs.append((own,j,ok,words))
                            if n<=3:
                                assert z.permits(j,x&z.masks[r],[z.message(r,w) for w in words])==ok
                                for old in product(*({z.message(r,w[:k]) for k in range(len(w)+1)} for w in words)):
                                    assert ok or not z.permits(j,x&z.masks[r],old)
                                    stale+=1
                    freq=Counter()
                    for t in ts:
                        for a in others:
                            w=proj(t,a)
                            freq.update(w[:k+1] for k in range(len(w)))
                    best=1+sum(freq.values())
                    for mask2 in range(1<<len(freq)):
                        trials+=1
                        assert trials<=1000000
                        cuts={w for i,w in enumerate(freq) if mask2>>i&1}
                        val=sum(freq[w] for w in cuts)
                        if val>=best:continue
                        def lab(w):
                            while w in freq and w not in cuts:w=w[:-1]
                            return w
                        good=set()
                        bad=set()
                        for own,j,ok,words in obs:
                            if ok:
                                good.add((own,j,tuple(map(lab,words))))
                            else:
                                for view in product(*({lab(w[:k]) for k in range(len(w)+1)} for w in words)):
                                    bad.add((own,j,view))
                        if not good&bad:best=val
                    price+=best
                    prices+=1
                assert price==z.cost
print(cases,prices,trials,stale)
